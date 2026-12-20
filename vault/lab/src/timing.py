"""Independent error-coordinate solution of the deterministic fixed-gain demonstration.

The translational truth cancels whenever the IMU is active. Propagate the
*error velocity* against the analytical secant velocity otherwise. Rebuild
publication states from a ring of error states, with receipt determined from
the schedule each time. No upstream simulation or browser outputs are inputs.
"""
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,REPO,folder,norm,get,dump
TICK=.002
MS=np.arange(0,12001,2)
N=MS.size
def experiment_path():
    t=MS/1000.
    p=np.array([5+1.6*np.sin(.76*t),4.6+1.05*np.cos(.96*t),1.43+.33*np.sin(1.9*t)]).T
    w=np.stack([5+2.65*np.sin(1.4*t),1.48+.91*np.sin(2.8*t)],-1)
    h=10.-p[:,1]
    yaw=np.arctan2(w[:,0]-p[:,0],h)
    pitch=np.arctan2(w[:,1]-p[:,2],np.hypot(w[:,0]-p[:,0],h))
    return np.column_stack([p,yaw,pitch,.8*np.sin(1.63*t)]),w

def project(pose):
    # The diagnostic error extends past wall borders, matching the ABI.
    y,p=pose[...,3],pose[...,4]
    d=np.stack((np.cos(p)*np.sin(y),np.cos(p)*np.cos(y),np.sin(p)),-1)
    assert (d[...,1]>1e-8).all()
    return (pose[...,:3]+d*((10-pose[...,1])/d[...,1])[...,None])[...,[0,2]]

def solve(masks,starts=4000,durations=2000,hz=20,delay=48,reset='unchanged',when=None,velocities=None):
    masks=np.atleast_1d(masks)
    n=len(masks)
    lost=np.where((MS[:,None]>=starts)&(MS[:,None]<np.add(starts,durations)),masks,0).astype(np.uint8)
    x,w=experiment_path()
    secant=np.diff(x[:,:3],axis=0)/TICK
    impulse=np.vstack([np.zeros((2,3)),np.diff(secant,axis=0)])
    delta=np.vstack([np.zeros((1,3)),np.diff(x[:,3:],axis=0)])
    noise=[np.sin(np.arange(N)[:,None]*.047+5.2*np.arange(6)+1.8*j)*std*np.array([1,1,1,.26,.26,.26])
           for j,std in enumerate([.004,.007,.105])]
    delays=(4,6,delay//2)
    periods=(4,5,500//hz)
    history=np.zeros((max(delays)+2,n,10)) # position error, angle error, velocity error, age in ms
    speed_error=np.zeros((N,n,3))
    pub=np.zeros((N,n,6))
    ages=np.zeros((N,n),dtype=np.int32)
    received=np.zeros((N,n),dtype=np.uint8)
    axes=np.zeros_like(received)
    capture_age=np.zeros_like(ages)
    corrections=np.zeros((N,n,3))
    drift=np.array([.21,-.08,.11])*TICK
    turn=np.array([.015,.007,-.009])*TICK
    for now in range(1,N):
        first=now
        received[now]=8-(lost[now]&8)
        for j,(lag,period) in enumerate(zip(delays,periods)):
            s=now-lag
            if s>0 and s%period==0:
                valid=(lost[s] & (1<<j))==0
                received[now] |= valid.astype(np.uint8)<<j
                if valid.any():first=min(first,s)
        e=history[(first-1)%len(history)].copy()
        for k in range(first,now+1):
            sensor=(lost[k]&8)==0
            if k>1:e[:,6:9]+=np.where(sensor[:,None],drift,-impulse[k])
            e[:,:3]+=TICK*e[:,6:9]
            e[:,3:6]+=np.where(sensor[:,None],turn,-delta[k])
            e[:,-1]+=2
            for j,(lag,period) in enumerate(zip(delays,periods)):
                if k%period or k+lag>now:continue
                enable=(lost[k]&(1<<j))==0
                innovation=noise[j][k]-e[:,:6]
                if j<2:
                    innovation[~enable]=0
                    e[:,:6]+=innovation*(.68,.39)[j]
                    e[:,6:9]+=innovation[:,:3]*(.027/.008,.019/.010)[j]
                    e[enable,-1]=0
                else:
                    allowed=(enable & (e[:,-1]>=24))[:,None] & (np.abs(innovation[:,:3])<=.4)
                    correction=np.where(allowed,.055*innovation[:,:3],0.)
                    e[:,:3]+=correction
                    if k+lag==now:
                        axes[now]=allowed@np.array([1,2,4])
                        capture_age[now]=e[:,-1]*enable
                        corrections[now]=1000*correction
            # Optional diagnostic intervention at the original publication epoch.
            # Retain the constraint when a later arrival revisits this historical state.
            if when is not None and reset!='unchanged':
                use=when==MS[k]
                if reset in ('position','both'):e[use,:3]=0
                if reset in ('velocity','both'):e[use,6:9]=0
                if reset=='fitted' and use.any():e[use,6:9]=velocities[use]-secant[k-1]  # convert to error coordinates
            history[k%len(history)]=e
        pub[now]=e[:,:6]
        speed_error[now]=e[:,6:9]
        ages[now]=e[:,-1]
    estimate=x[:,None,:]+pub
    wall=project(estimate)
    tip_mm=norm(pub[:,:,:3])*1000
    wall_mm=norm(wall-w[:,None,:])*1000
    return dict(velocity_error=speed_error,estimate=estimate,wall=wall,tip_mm=tip_mm,wall_mm=wall_mm,age_ms=ages,loss=lost,
                received=received,axes=axes,capture_age=capture_age,correction_mm=corrections)

def angles(q):
    return Rotation.from_euler('ZXY',q[:,3:6]*[-1,1,1])

def subset_scores(d):
    x,_=experiment_path()
    y=angles(x)
    rows=[]
    for j in range(16):
        v=d['tip_mm'][:,j]
        age=d['age_ms'][:,j]
        count=np.flatnonzero(v>20)
        deg=np.rad2deg((y.inv()*angles(d['estimate'][:,j])).magnitude())
        rows.append([j,v.max(),d['wall_mm'][:,j].max(),deg.max(),2*(age>80).sum(),MS[count[0]] if len(count) else -1,v[age<=80].max()])
    return pd.DataFrame(rows,columns='mask tip wall angle held breach shown'.split())

def phases(out):
    rows=[]; returns=[]
    for duration in (100,250,500,1000,2000):
        starts=1000+246*np.arange(33)
        d=solve(np.tile([3,7],33),starts.repeat(2),duration)
        for k,start in enumerate(starts):
            j=2*k
            peak=d['tip_mm'][:,j:j+2].max(0)
            breach=np.flatnonzero(d['tip_mm'][:,j]>20)
            rows.append([duration,start,*peak,MS[breach[0]]-start if len(breach) else np.nan,2*(d['age_ms'][:,j]>80).sum()])
            end=start+duration
            epochs=np.flatnonzero((MS>=end)&((d['received'][:,j]&3)!=0))[:6]
            assert len(epochs)==6
            for epoch,tick in enumerate(epochs,1):
                returns.append([duration,start,epoch,MS[tick]-end,d['tip_mm'][tick,j],d['wall_mm'][tick,j],d['received'][tick,j]&3])
    paired=pd.DataFrame(rows,columns='duration start withU solo first held'.split())
    recovered=pd.DataFrame(returns,columns='duration start epoch ms tip wall sources'.split())
    for file,frame in [('paired',paired),('restart',recovered)]:
        frame.to_csv(out/(file+'.csv'),index=False)
        np.testing.assert_allclose(frame.to_numpy(),pd.read_csv(REPO/'docs'/(file+'.csv')).to_numpy(),rtol=0,atol=5.1e-7,equal_nan=True)
    grp=paired.assign(improved=paired.withU<paired.solo-1e-8,unchanged=abs(paired.withU-paired.solo)<1e-8).groupby('duration')
    wins=grp[['improved','unchanged']].sum()
    wins.to_csv(out/'phase_wins.csv')
    control=recovered.assign(fail=recovered.tip>20).groupby(['duration','epoch']).agg(
        tip_max_mm=('tip','max'),faults=('fail','sum'),wall_max_mm=('wall','max'),delay_max_ms=('ms','max'))
    control.to_csv(out/'restart_policy.csv')
    return wins.reset_index().to_dict('records')

def evaluate():
    out=folder('timing')
    d=solve(np.arange(16))
    x,w=experiment_path()
    np.savez_compressed(out/'fixed_gain.npz',time_ms=MS,truth=x,true_wall=w,**d)
    mask=3
    s={k:v[:,mask] for k,v in d.items()}
    h=s['wall']
    live=s['age_ms']<=80
    bounded=((h>=0)&(h<=[10,3])).all(-1)
    data=np.column_stack([MS,x,s['estimate'],w,h,s['tip_mm'],s['wall_mm'],s['age_ms'],s['loss'],
        np.zeros(N),np.full(N,511),np.full(N,511),4*((s['loss']&2)==0),9*((s['loss']&1)==0),
        live,live&bounded,s['received'],s['axes'],s['capture_age'],s['correction_mm'],np.full(N,20),np.full(N,48)])
    raw=pd.read_csv(RUN/'browser/installed-blackout.csv')
    frame=pd.DataFrame(data,columns=raw.columns)
    frame.to_csv(out/'blackout.csv',index=False)
    diff={}
    for version in ['installed','commit']:
        orig=pd.read_csv(RUN/f'browser/{version}-blackout.csv')
        np.testing.assert_allclose(data,orig.to_numpy(),rtol=0,atol=1e-7)
        diff[version]=(frame-orig).abs().max().to_dict()
    scores=subset_scores(d)
    scores.to_csv(out/'subsets.csv',index=False)
    np.testing.assert_allclose(scores.to_numpy(),pd.read_csv(REPO/'docs/subsets.csv').to_numpy(),atol=5.1e-7,rtol=0)
    print('16 masks match. Max delta in 36 browser columns:',max(diff['installed'].values()),flush=True)
    marks=[3992,4000,4002,4048,4074,4098,4198,4232,5748,5996,6000,6008,6012,6016,6116]
    cut=frame.loc[frame.time_ms.isin(marks),'time_ms tip_mm wall_mm loss_mask arrivals_mask uwb_axes_mask uwb_capture_optical_age_ms optical_age_ms age_ok wall_output'.split()].copy()
    cut['no_radio_tip_mm']=d['tip_mm'][np.array(marks)//2,7]
    cut.to_csv(out/'events.csv',index=False)
    print(cut.to_string(index=False),flush=True)
    pairs=phases(out)
    print(pairs,flush=True)
    rates=[]
    for r in get(REPO/'docs/rates.json'):
        t=solve([3],hz=r['hz'],delay=r['lag'])
        accepted=np.flatnonzero(t['axes'][:,0]>0)
        permitted=t['age_ms'][:,0]<=80
        vals=[r['hz'],r['lag'],np.count_nonzero(t['received']&4),len(accepted),MS[accepted[0]],t['tip_mm'].max(),t['wall_mm'][permitted,0].max()]
        np.testing.assert_allclose(vals,list(r.values()),atol=1e-7,rtol=0)
        rates.append(vals)
    pd.DataFrame(rates,columns=list(r)).to_csv(out/'rates.csv',index=False)
    dump(out/'validation.json',dict(browser_deltas=diff,rows=N,subsets=len(scores),phases=pairs,rate_tests=len(rates),restart_epochs=990))
    print('All timing checks passed')
if __name__=='__main__':evaluate()
