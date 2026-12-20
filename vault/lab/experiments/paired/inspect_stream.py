"""Audit a saved two-instrument replay as an independent downstream reader.
Requires NumPy and SciPy. Deliberately avoids producer, tracker and wire module imports.
"""
from collections import Counter
from pathlib import Path
import csv,gzip,hashlib,json,math,sys
import numpy as np
from scipy.spatial.transform import Rotation
IDS=('OT-17','OT-42')
def rows(path):
    with path.open() as f:return list(csv.DictReader(f))
def equal(a,b):
    return np.allclose(a,b,rtol=1e-10,atol=1.e-8,equal_nan=True)
def verify(base):
    conf=json.loads((base/'assumptions.json').read_text())
    assert conf['grid_s']==.01 and conf['ticks']==800
    truth={d:dict(np.load(base/(d+'-truth.npz'))) for d in IDS}
    metrics={(q['plan'],q['device_id']):q for q in rows(base/'per-draw.csv') if q['draw']=='0'}
    out=[]
    for path in sorted(base.glob('*/poses.jsonl.gz')):
        key=path.parent.name
        case=next(c for c in conf['cases'] if c['key']==key)
        actions=rows(path.parent/'actions.csv')
        events={(int(q['time_ms'])*1000,q['device_id']):q for q in rows(path.parent/'timeline.csv')}
        channels={q['observation']:q for q in rows(path.parent/'channels.csv')}
        routed=Counter()
        for q in rows(path.parent/'decisions.csv'):
            if q['action']!='use':continue
            channel=channels[q['observation']]
            d=channel['routed_to']
            assert q['routed_to']==d and q['receipt_ms']==channel['receipt_ms']
            if channel['actual_owner']!=d:
                assert key in ('identity-order','identity-swap')
                routed[d]+=1
            now=int(q['receipt_ms'])//10
            v=conf['visits'][case['profile']][d][int(channel['visit'])-1]
            assert v[0]<=int(channel['capture_ms'])//10<=now<v[1]
        with gzip.open(path,'rt') as f:msgs=list(map(json.loads,f))
        assert len(msgs)==len(actions)==len(events)==1600
        lookup={(m['pose_us'],m['device_id']):m for m in msgs}
        assert set(lookup)==set(events)=={(10000*k,d) for k in range(800) for d in IDS}
        for m,a in zip(msgs,actions):
            assert a['device_id']==m['device_id'] and 1000*int(a['time_ms'])==m['pose_us']
        acts={(a['device_id'],int(a['time_ms'])//10):a for a in actions}
        for d in IDS:
            total=Counter();visits=conf['visits'][case['profile']][d]
            pen=None;num=0
            for k in range(800):
                m=lookup[k*10000,d];meta=events[k*10000,d]
                st=m['status'];total[st]+=1
                assert m['schema']=='object-tracking/2' and meta['event']==st
                visit=sum(k>=a for a,b in visits)
                start=visits[visit-1][0] if visit else 0
                present=any(a<=k<b for a,b in visits)
                assert (m['visit'],m['seq'],m['trigger'])==(visit,k-start,present)
                assert present==(m['reason']!='absent')
                if not present:total['absent']+=1
                issued=st!='unavailable'
                valid=m['valid']
                assert all(valid[s] is issued for s in ('axis','tip','attitude','centre'))
                if not issued:
                    assert not valid['wall'] and all(m[z] is None for z in ('tip_m','axis','wall_xz_m','xyzw','centre_m'))
                else:
                    age=k*10000-m['optical_us']
                    assert 0<=age<=80000 and ((age<=30000)==(st=='current')) and present
                    assert m['optical_us']>=start*10000
                    rot=Rotation.from_quat(m['xyzw'])
                    axis=rot.apply([0.,1.,0.])
                    tip=m['centre_m']+.18*axis
                    assert equal(axis,m['axis']) and equal(tip,m['tip_m'])
                    dist=(10-tip[1])/axis[1] if axis[1]>1e-8 else -1.
                    hit=(tip+axis*dist)[[0,2]]
                    wall_ok=bool(dist>0 and np.all((hit>=0)&(hit<=[10.,3.])))
                    assert valid['wall'] is wall_ok
                    assert equal(hit,m['wall_xz_m']) if wall_ok else m['wall_xz_m'] is None
                    g=truth[d]
                    ang=math.degrees((rot.inv()*Rotation.from_matrix(g['r'][k])).magnitude())
                    errors=[1000*math.dist(m['centre_m'],g['p'][k]),1000*math.dist(tip,g['tip'][k]),
                            1000*math.dist(hit,g['wall'][k]) if wall_ok else math.nan,ang]
                    target=[float(meta[x] or 'nan') for x in ('centre_mm','tip_mm','wall_mm','angle_deg')]
                    assert equal(errors,target),(key,d,k,errors,target)
                    if not (wall_ok and errors[0]<=20 and errors[1]<=20 and errors[2]<=50):
                        total['incorrect']+=1
                        if st=='current':total['draw_error']+=1
                mark=(visit,m['stroke']) if st=='current' and valid['wall'] and present else None
                expected='hold' if mark is None else 'append' if mark==pen else 'start'
                pen=mark;num+=int(expected=='start')
                action=acts[d,k]
                assert expected==action['action'] and num==int(action['segment'])
            z=metrics[key,d]
            assert all(total[c]==int(z[c]) for c in ('current','predicted'))
            assert total['unavailable']==int(z['unavailable'])+total['absent']
            assert (total['incorrect'],total['draw_error'],num)==tuple(int(z[c]) for c in ('wrong_issued','wrong_current','segments'))
            out.append(dict(case=key,device_id=d,wrong_binding=routed[d],segments=num,**{c:total[c] for c in
              ('absent','current','predicted','unavailable','incorrect','draw_error')}))
    assert len(out)==32
    return out
if __name__=='__main__':
    out=verify(Path(sys.argv[1]))
    if len(sys.argv)>2:
        with open(sys.argv[2],'x') as f:
            t=csv.DictWriter(f,fieldnames=list(out[0]));t.writeheader();t.writerows(out)
    print('Checked',len(out),'series and',800*len(out),'individually addressed status messages.')
    print('Unsafe controls only:',[(r['case'],r['device_id'],r['wrong_binding'],r['draw_error']) for r in out if r['wrong_binding']])
