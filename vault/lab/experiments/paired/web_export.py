"""Make the web replay from sealed device-addressed logs. Nothing here resamples a pose."""
from pathlib import Path
import csv,gzip,base64,hashlib,math,json,sys,re
import numpy as np
from scipy.spatial.transform import Rotation
from plates_pair import table
from room import IDS,truth
from wire import decode,Sink
from common import ROOT,sha,dump
SELECT=['visits-first','visits-second','visits-alternate','visits-joint',
        'clear-reserved','clear-phase','clear-common','mixed-common','mixed-bias_open',
        'identity-coded','identity-order','identity-erased','identity-swap','identity-overlap']
def read_csv(path):
    with path.open() as f:return list(csv.DictReader(f))
def compress(raw):
    return base64.b64encode(raw).decode('ascii')
def playback(folder,out):
    manifest=json.loads((folder/'manifest.json').read_text())
    if 'files' in manifest:manifest=manifest['files']
    def checked(key):
        p=folder/key
        assert sha(p)==manifest[key],key
        return p
    g={d:truth(d) for d in IDS}
    reference={}
    for d in IDS:
        a=g[d]
        q=Rotation.from_matrix(a['r'][:800]).as_quat()
        reference[d]=np.column_stack([a['p'][:800],q,a['tip'][:800],a['wall'][:800]]).tolist()
    data=dict(schema='object-tracking/replay-1',batch=folder.name,
         seal=sha(folder/'manifest.json'),ids=list(IDS),sample_us=10000,n=800,wall_y_m=10,
         reference_order='centre xyz, quaternion xyzw, tip xyz, wall xz. Hidden synthetic scoring trajectory.',
         reference=reference,trials={})
    report=[]
    for key in SELECT:
        file=checked(key+'/poses.jsonl.gz')
        opts=json.loads(checked(key+'/assumptions.json').read_text())
        assert opts['plan']['key']==key and set(opts['enabled'])==set(IDS)
        logs={(r['device_id'],int(r['time_ms'])):r for r in read_csv(checked(key+'/timeline.csv'))}
        actions={(r['device_id'],int(r['time_ms'])):r for r in read_csv(checked(key+'/actions.csv'))}
        assert len(actions)==len(logs)==1600
        seen=set();stats={d:dict(current=0,predicted=0,unavailable=0,absent=0,wrong=0,strokes=0,present=0) for d in IDS}
        sink=Sink()
        with gzip.open(file,'rb') as stream:
            for raw in stream:
                m=decode(raw);d=m['device_id'];u=m['pose_us'];k=u//10000;t=(d,k*10)
                assert t not in seen and u==10000*k and d in IDS
                seen.add(t)
                s=stats[d];kind=m['status']
                s[kind]+=1
                item=logs[t]
                if m['reason']=='absent':
                    assert not int(item['visit'])
                    s['absent']+=1
                else:
                    s['present']+=1
                    assert int(item['visit'])==m['visit']
                    if sink.lanes[d].visit!=m['visit']:sink.begin(d,m['visit'],u)
                action=sink.receive(d,raw,u)
                assert action==actions[t]['action'],(key,t,action,actions[t])
                s['strokes']+=int(action=='start')
                assert kind==item['event']
                if kind=='unavailable':continue
                e=[]
                for a,b in [('centre_m','p'),('tip_m','tip'),('wall_xz_m','wall')]:
                    err=math.inf if m[a] is None else 1000*math.dist(m[a],g[d][b][k])
                    y=item[{'centre_m':'centre_mm','tip_m':'tip_mm','wall_xz_m':'wall_mm'}[a]]
                    if math.isfinite(err):assert abs(float(y)-err)<1e-6,(key,t,b,y,err)
                    else:assert not y
                    e.append(err)
                ok=e[0]<=20 and e[1]<=20 and e[2]<=50
                assert (item['good']=='True')==ok
                if kind=='current':s['wrong']+=int(not ok)
        assert len(seen)==1600
        for d,s in stats.items():
            assert s['present']+s['absent']==800
            assert s['strokes']==opts['summary'][d]['draw0_segments']
            report.append(dict(plan=key,device_id=d,**s))
        data['trials'][key]=dict(sha256=sha(file),packets=compress(file.read_bytes()),summary=stats,plan=opts['plan'])
        print(key,'current / wrong',[(s['current'],s['wrong']) for s in stats.values()])
    (out/'replay.json').write_text(json.dumps(data,ensure_ascii=True,allow_nan=False,separators=(',',':'))+'\n')
    with (out/'replay.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=report[0].keys());w.writeheader();w.writerows(report)
    print('Replay',len(report)*800,'messages',sha(out/'replay.json'))
if __name__=='__main__':
    run,dest=sys.argv[1:]
    assert re.fullmatch('DP-[A-Za-z0-9-]+',run) and re.fullmatch('WB-[A-Za-z0-9-]+',dest)
    out=ROOT/'runs'/dest;out.mkdir(parents=True,exist_ok=False)
    playback(table(run),out)
    dump(out/'manifest.json',{p.name:sha(p) for p in sorted(out.iterdir())})
