"""Causal restart by fitting velocity from timestamped pose measurements."""
import pandas as pd
import numpy as np
from timing import solve,experiment_path,MS
from common import norm,folder

def fit_velocity(capture_ms,positions,scale):
    """There is no reference trajectory or velocity input to this function."""
    t=(capture_ms-capture_ms[-1])/1000.
    A=np.stack([np.ones_like(t),t],axis=1)/scale[:,None]
    assert np.linalg.matrix_rank(A)==2
    return np.linalg.lstsq(A,positions/scale[:,None],rcond=None)[0][1]

def prepare_packets():
    truth,_=experiment_path()
    rows=[]
    for sensor,period,delay,ampl in [('IR',8,8,.004),('LH',10,12,.007)]:
        t=MS[(MS>0)&(MS%period==0)]
        wave=.047*(t[:,None]//2)+5.2*np.arange(3)+(1.8 if sensor=='LH' else 0.)
        measured=truth[t//2,:3]+ampl*np.sin(wave)
        rows.extend((int(ti),int(ti+delay),sensor,ampl,*pos) for ti,pos in zip(t,measured))
    return pd.DataFrame(rows,columns='capture_ms arrival_ms source amplitude_m x_m y_m z_m'.split()).sort_values(['arrival_ms','capture_ms'])

def fit_after_gap(all_packets,end,epoch):
    # In a long complete blackout there is no packet still in flight after return.
    # The first optical packet following staleness begins the sample set.
    fresh=all_packets[all_packets.capture_ms>=end]
    release=fresh.arrival_ms.unique()[epoch-1]
    now=fresh[fresh.arrival_ms<=release]
    assert (now.capture_ms<=now.arrival_ms).all() and (now.arrival_ms<=release).all()
    v=fit_velocity(now.capture_ms.to_numpy(),now[['x_m','y_m','z_m']].to_numpy(),now.amplitude_m.to_numpy())
    return release,v,len(now)

def main():
    out=folder('timing')
    s=pd.read_csv(out/'unseen_onsets.csv')
    starts=s.start_ms.unique()
    packets=prepare_packets()
    packets.to_csv(out/'optical_before_mask.csv',index=False)
    rows=[]
    for gap in [2500,3000]:
        test=[]
        for epoch in [3,6,10]:
            for t in starts:
                k,v,n=fit_after_gap(packets,t+gap,epoch)
                test.append((t,epoch,k,*v,n))
        a=np.array(test)
        start=a[:,0].astype(int); when=a[:,2].astype(int)
        baseline=solve(np.full(len(starts),3),starts,gap)
        changed=solve(np.full(len(start),3),start,gap,reset='fitted',when=when,velocities=a[:,3:6])
        for j,(t,epoch,k,vx,vy,vz,n) in enumerate(test):
            i=j%len(starts)
            assert t==starts[i]
            m=k//2
            np.testing.assert_allclose(baseline['estimate'][:m+1,i],changed['estimate'][:m+1,j],rtol=0,atol=1e-11)
            vals=[]
            for trial,index in [(baseline,i),(changed,j)]:
                vals.extend([norm(trial['velocity_error'][m,index]),trial['tip_mm'][m:m+51,index].max(),
                             trial['wall_mm'][m:m+51,index].max()])
            rows.append([gap,t,epoch,k,k-t-gap,n,vx,vy,vz,*vals])
    raw=pd.DataFrame(rows,columns='gap_ms start_ms epoch delivery_ms delay_ms packets vx vy vz base_dv_mps base_tip_mm base_wall_mm new_dv_mps new_tip_mm new_wall_mm'.split())
    raw.to_csv(out/'slope_trials.csv',index=False)
    report=raw.assign(base_bad=raw.base_tip_mm>20,new_bad=raw.new_tip_mm>20,better=raw.new_tip_mm<raw.base_tip_mm).groupby(['gap_ms','epoch']).agg(
        delay_max_ms=('delay_ms','max'),base_fail=('base_bad','sum'),fit_fail=('new_bad','sum'),improved=('better','sum'),
        base_worst_mm=('base_tip_mm','max'),fit_worst_mm=('new_tip_mm','max'),
        base_dv_med=('base_dv_mps','median'),fit_dv_med=('new_dv_mps','median'),fit_wall_max_mm=('new_wall_mm','max'))
    report.to_csv(out/'slope_summary.csv')
    print(report.round(4).to_string())
if __name__=='__main__':main()
