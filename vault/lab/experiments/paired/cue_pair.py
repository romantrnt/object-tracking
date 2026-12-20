"""Where a perfect blackout indicator could act on two current streams.
Keep physical error out of policy construction. Exact-count controls sort past a deadline
and are explicitly retrospective. A circular shift is a negative control only.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import sys,re,json,shutil
from common import ROOT,dump,sha
from plates_pair import table
def lag(x,dt):
    return np.r_[np.zeros(dt,bool),x[:-dt]] if dt else x.copy()
def rising(x):return x&~np.r_[[[False]*x.shape[1]],x[:-1]]
def since(x):
    i=np.arange(len(x))[:,None]
    s=np.maximum.accumulate(np.where(rising(x),i,-1),axis=0)
    return np.where(x,i-s,-1)
def matched(use,n,key):
    # Deterministic. Exclude unavailable ticks, and break ties chronologically.
    assert np.isfinite(key[use]).all()
    order=np.argsort(np.where(use,key,np.inf),axis=0,kind='stable')
    ranks=np.argsort(order,axis=0)
    rejected=ranks<n
    assert np.array_equal(rejected.sum(0),n) and not (rejected&~use).any()
    return rejected
def policies(a):
    use=a['use'];elapsed=since(use)
    yield 'fresh',np.zeros_like(use)
    for k in range(1,11):yield 'acquire-'+str(k*10),elapsed<k
    for sig in [4,5,6,7,8,10,12,15]:
        yield f'sd-{sig}',a['sigma_mm']>sig
    for label,x in [('device',a['blind']),('room',a['cue']>0)]:
        for delay in [0,1,10]:
            veto=lag(x,delay)[:,None]&use
            yield label+'-'+str(delay*10),veto
            if delay==0:
                n=veto.sum(0)
                for rule,key in [('sd',-a['sigma_mm']),('age',elapsed)]:
                    yield label+'-match-'+rule,matched(use,n,key)
def process(folder,dest):
    meta=json.loads((folder/'setup.json').read_text())
    for k,v in json.loads((folder/'manifest.json').read_text()).items():assert sha(folder/k)==v
    record=[];shifts=[];events=[];joint=[]
    for plan in meta['cases']:
        combined={}
        for device in ('OT-17','OT-42'):
            with np.load(folder/f'{plan}.{device}.npz') as z:a=dict(z)
            use=a['use'];good=a['good'];wrong=use&~good
            live=a['present'];visible=live&~a['blind']
            starts=since(use)
            for k,j in zip(*np.where(wrong)):
                events.append(dict(plan=plan,device_id=device,draw=j,display_ms=(k+1)*10,
                    blind=a['blind'][k],room=a['cue'][k]>0,streak_ms=10*starts[k,j],
                    **{c:a[c][k,j] for c in ('sigma_mm','centre_mm','tip_mm','wall_mm','axis_deg')}))
            for name,veto in policies(a):
                keep=use&~veto
                assert not (keep&~live[:,None]).any()
                lost=use&~keep
                for j in range(keep.shape[1]):
                    m=keep[:,j];off=lost[:,j]
                    record.append(dict(plan=plan,device_id=device,policy=name,draw=j,present=live.sum(),
                        used=m.sum(),wrong=(m&wrong[:,j]).sum(),saved=(off&wrong[:,j]).sum(),
                        vetoed=off.sum(),lost_good=(off&good[:,j]).sum(),
                        visible_lost=(off&visible).sum(),foreign=(off&visible&(a['cue']>0)).sum(),
                        visible_good_lost=(off&visible&good[:,j]).sum(),
                        fragments=(m&~np.r_[False,m[:-1]]).sum()))
                if name in combined:
                    m0,g0,p0=combined[name]
                    for j in range(use.shape[1]):
                        both=m0[:,j]&keep[:,j]
                        joint.append(dict(plan=plan,policy=name,draw=j,present=(p0&live).sum(),
                            both=both.sum(),both_good=(both&g0[:,j]&good[:,j]).sum()))
                else:combined[name]=(keep,good,live)
            for label,x in [('device',a['blind']),('room',a['cue']>0)]:
                # Negative control across the complete 800-tick sequence, including the censored boundary.
                # Do not match on errors. The all-shifts distribution changes both suppression count and time.
                base=use.sum(1);err=wrong.sum(1)
                for k in range(len(x)):
                    y=np.roll(x,k)
                    shifts.append(dict(plan=plan,device_id=device,signal=label,shift=k,
                                       vetoed=base[y].sum(),saved=err[y].sum()))
        print(plan,'tested')
    df=pd.DataFrame(record)
    rows=df.groupby(['plan','device_id','policy'],as_index=False).sum(numeric_only=True).drop(columns='draw')
    assert (rows.vetoed==rows.lost_good+rows.saved).all()
    assert (rows.foreign<=rows.visible_lost).all()
    for key,p in df.groupby(['plan','device_id','draw']):
        r=p.set_index('policy')
        assert (r.saved+r.wrong==r.loc['fresh','wrong']).all()
        for k in ('room','device'):
            for rule in ('age','sd'):assert r.loc[k+'-match-'+rule,'used']==r.loc[k+'-0','used']
    for name,y in [('detail',df),('errors',pd.DataFrame(events)),('paired',pd.DataFrame(joint)),
                   ('shifts',pd.DataFrame(shifts)),('summary',rows)]:
        y.to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    dump(dest/'setup.json',dict(source=folder.name,manifest=sha(folder/'manifest.json'),
        status='Synthetic upper bound on timing and specificity for a direct blackout veto. No RF input used to detect occlusion.',
        blind='Any LOS loss in room = at least one present instrument has both optical proxies blocked at the display tick.',
        fresh='DX-001, 10 ms forecast and display, current only with 30 ms max age at use. Same visit. No processor losses.',
        age='The matched age rule sorts by time since a new eligible run began. Retrospective within each device, draw and schedule.',
        sd='Pre-forecast sqrt(trace(P_tip)), mm. A ranking diagnostic, not a bound. Match-sd is retrospective.',
        acquire='Additional ms withheld from the first eligible output after any gap. No clock reset of the other device.',
        saved='Previously wrong draws suppressed. Lost good excludes them. Foreign is all vetoed visible outputs coinciding with a loss of the other device.',
        shifts='All 799 non-zero circular shifts plus unshifted signal. The same shifts are applied to all draws. Timing diagnostic, unmatched coverage.'))
    shutil.copy(Path(__file__),dest/'cue_pair.py')
    dump(dest/'manifest.json',{p.name:sha(p) for p in sorted(dest.glob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    x,y=sys.argv[1:];assert re.fullmatch('PG-[a-zA-Z0-9-]+',x) and re.fullmatch('PC-[a-zA-Z0-9-]+',y)
    dest=ROOT/'runs'/y;dest.mkdir(parents=True,exist_ok=False)
    process(table(x),dest)
