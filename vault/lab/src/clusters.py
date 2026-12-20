"""Dependent range faults. Synthetic controlled comparison on the delayed navigation trajectory.
Same arrays per anchor in both distributions, permuted by whole histories across draws.
"""
from dataclasses import replace
from time import perf_counter
import numpy as np,pandas as pd
from scipy.stats import chi2
from common import *
from navigation import replay,standard,bootstrap
from synthetic import create
import sqrt_filter as sf

N=256
K0=150
STEPS=np.arange(K0,350,10)
SENSOR_SEED=121903
FAULT_SEED=498248
DRAW_SEED=323099
SIG=.06
SITES=np.array([(NODES[:,j]<edge if side==0 else NODES[:,j]>edge)
    for j,edge in enumerate((5.,5.,1.66)) for side in (0,1)],float)
SITES[4:,8]=0
assert np.all(SITES.sum(1)==4)
WEST=np.flatnonzero(SITES[0])
STRATEGIES=('plain','hard','reverse','soft','burst','side','oracle')
def faults(n):
    """Stationary chain, p01=.18 p11=.78. Offset mean .16 m while active, plus nominal range noise."""
    a,b=np.random.default_rng(FAULT_SEED),np.random.default_rng(DRAW_SEED)
    joint=np.zeros((len(STEPS),n,9))
    active=a.random(n)<.45
    for i,k in enumerate(STEPS):
        if i:active=a.random(n)<np.where(active,.78,.18)
        tail=.070+a.exponential(.075,size=(n,1))+a.exponential(.015,size=(n,4))
        joint[i][:,WEST]=active[:,None]*tail
    shuffled=joint.copy()
    perm=np.stack([b.permutation(n) for _ in WEST])
    for j,p in zip(WEST,perm):shuffled[:,:,j]=joint[:,p,j]
    np.testing.assert_equal(np.sort(shuffled,axis=1),np.sort(joint,axis=1))
    return dict(clear=np.zeros_like(joint),joint=joint,shuffled=shuffled),perm

def prior(z):
    sub=replace(z,imu=z.imu[:K0])
    return replay(sub,standard('chain','inertial'))[0][-1]
def step(x,z,k):
    return sf.predict(x,z.imu[k,:,:3],z.imu[k,:,3:])

def linear(x,m,sd=SIG):
    v=(x.p+x.r@TAG)[:,None]-NODES
    d=norm(v)
    u=v/d[...,None]
    H=np.zeros((len(d),9,15))
    H[:,:,:3]=u
    H[:,:,6:9]=-u@x.r@skew(TAG)
    y=m-d
    A=H@x.root
    S=A@tr(A)+np.eye(9)*sd**2
    # Whiten the full burst before any censoring. The prior creates cross-range terms.
    solved=np.linalg.solve(S,y[...,None])[...,0]
    nis=(y*solved).sum(-1)
    single=y**2/np.diagonal(S,axis1=-2,axis2=-1)
    return H,y,S,solved,nis,single

def correct(x,m,scheme,oracle_bad=None,sd=SIG):
    H,y,S,sinv,prior_nis,single=linear(x,m,sd)
    n=len(S)
    reject=np.zeros((n,9),bool)
    if scheme=='side':
        # Six possible sets of four. GLRT for a positive common distance shift on one face.
        denom=np.sqrt((SITES.T*np.linalg.solve(S,np.broadcast_to(SITES.T,(n,9,6)))).sum(axis=1))
        score=(sinv@SITES.T)/denom
        best=np.argmax(score,axis=1)
        reject=(score.max(1)>3.2)[:,None]&(SITES[best]>0)
        reject|=single>9
    elif scheme=='burst':reject[:]=(prior_nis>chi2.ppf(.9973,9))[:,None]
    elif scheme=='oracle':
        if oracle_bad is None:raise ValueError('Oracle requires labels')
        reject=oracle_bad
    elif scheme in ('hard','soft','reverse'):
        for a in (range(8,-1,-1) if scheme=='reverse' else range(9)):
            x,scalar,drop=sf.ranging(x,m[:,a],NODES[a],sd,gate=scheme!='soft',cauchy=scheme=='soft')
            single[:,a]=scalar
            reject[:,a]=drop
        return x,reject,prior_nis,single
    elif scheme!='plain':raise ValueError(scheme)
    # Zero rows exactly remove factors while keeping the same vectorized problem dimensions.
    x1,_,_=sf.update(x,H*(~reject)[...,None],y*(~reject),np.full(9,sd))
    return x1,reject,prior_nis,single

def sequence(initial,z,measurement,scheme,oracle_bad=None,sd=SIG,correction=correct):
    x=initial
    pred=[];R=[];J=[];A=[];elapsed=[]
    for i,k in enumerate(STEPS):
        # Positions before delivery are already published. Keep them intact.
        y=x
        for j in range(5):
            pred.append(y.tip())
            if j<4:y=step(y,z,k+j)
        start=perf_counter()
        if scheme!='none':
            x,r,nis,scalar=correction(x,measurement[i],scheme,None if oracle_bad is None else oracle_bad[i],sd)
            R.append(r);J.append(nis);A.append(scalar)
        for j in range(5):x=step(x,z,k+j)
        elapsed.append(perf_counter()-start)
        for j in range(5,10):
            pred.append(x.tip())
            if (i,j)!=(len(STEPS)-1,9):x=step(x,z,k+j)
    return x,np.stack(pred),np.array(R),np.array(J),np.array(A),np.array(elapsed)

def endpoint(x,truth):
    return sf.nees(x,truth.p[349],truth.v[349],truth.r[349],truth.ba[349],truth.bg[349])

def example(out):
    # Four anchors on the west face report exact ranges to a point 420 mm east.
    # The other five see the true point. Test a calibrated and a displaced prior.
    p=np.array([[5.,5.,1.5]]);R=np.eye(3)[None]
    shifted=p+[.42,0.,0.]
    m=norm((p+R@TAG)[:,None]-NODES)
    wrong=norm((shifted+R@TAG)[:,None]-NODES)
    obs=np.where(SITES[0]>0,wrong,m)
    assert (wrong[0,WEST]>m[0,WEST]).all()
    rows=[]
    for label,start in [('centred',p),('drifted',shifted)]:
        x=sf.initialize(start,p*0,R)
        prior_mm=(x.p-p)[0,0]*1000
        for strategy in ('hard','reverse','side','burst','soft','oracle'):
            x1,drop,nis,single=correct(x,obs,strategy,(SITES[0]>0)[None] if strategy=='oracle' else None)
            for i in range(9):
                rows.append(dict(start=label,method=strategy,prior_mm=prior_mm,posterior_mm=(x1.p-p)[0,0]*1000,
                    node=i+1,biased=bool(SITES[0,i]),added_mm=(obs-m)[0,i]*1000,
                    residual_mm=(obs-norm((start+R@TAG)[:,None]-NODES))[0,i]*1000,
                    burst_nis=nis[0],scalar_nis=single[0,i],rejected=bool(drop[0,i])))
    d=pd.DataFrame(rows)
    d.to_csv(out/'masking.csv',index=False)
    s=d.query('method=="hard" and start=="drifted"')
    assert s[s.biased].rejected.sum()==0 and s[~s.biased].rejected.sum()>=4
    print(d.query('method=="hard"').groupby(['start','biased']).rejected.sum())

def diagnose(out,n=N):
    truth,z=create('chain',n,root=SENSOR_SEED)
    cases,perm=faults(n)
    init=prior(z)
    control=z.range_m[STEPS]
    tip=(truth.p+truth.r@TIP)[150:350,None]
    dump(out/'design.json',dict(source='Synthetic delayed rigid-body motion',sensor_seed=SENSOR_SEED,
        fault_seed=FAULT_SEED,shuffle_seed=DRAW_SEED,draws=n,imu_hz=100,radio_hz=10,radio_lag_ms=50,sd_m=SIG,
        first_gap_ms=1500,last_gap_sample_ms=3490,station_faces=SITES,policies=STRATEGIES,
        active_probability=.45,inactive_to_active=.18,active_to_active=.78,affected_1based=WEST+1,
        active_extra_m='0.070 + common exponential mean 0.075 + individual exponential mean 0.015',
        comparison='Identical set of excess histories for each node, assigned to draws jointly or permuted separately at each affected node.',
        diagnostics='NEES at 3.49 s. Prior NIS per nine-dimensional vector before selection, scalar NIS sequential for hard/soft/reverse. Acceptance-conditioned values are descriptive.',
        timing='perf_counter seconds per 256-draw batch for measurement correction, prior diagnostics and five replayed increments, host load uncontrolled.'))
    np.savez_compressed(out/'inputs.npz',capture_tick=STEPS,ranges_m=control,permutations=perm,**cases)
    rows=[];samples=[];paired=[];data={};timings=[];bands=[]
    for dim,stat in [(9,'joint NIS'),(15,'NEES')]:
        bands.append(dict(stat=stat,dof=dim,draws=n,ideal_mean=dim,
            lower=chi2.ppf(.025,dim*n)/n,upper=chi2.ppf(.975,dim*n)/n))
    pd.DataFrame(bands).to_csv(out/'reference.csv',index=False)
    def savecase(case,policy,excess,sd=SIG):
        key=case+'-'+policy
        strategy=policy if policy!='overconfident' else 'plain'
        bad=excess>0
        x,T,D,J,A,times=sequence(init,z,control+excess,strategy,bad if strategy=='oracle' else None,sd)
        err=1000*norm(T-tip)
        peak=err.max(0)
        nees=endpoint(x,truth)
        success=peak<=20
        data[key]=peak
        rec=dict(case=case,method=policy,n=n,median_mm=np.median(peak),
            p95_mm=np.quantile(peak,.95,method='inverted_cdf'),worst_mm=peak.max(),pass20=success.sum(),
            mean_nees=nees.mean(),ellipsoid95=(nees<=chi2.ppf(.95,15)).mean(),
            tip_time20=(err<=20).mean(),draws_above100=(peak>100).sum())
        if len(J):
            rec.update(first_nis=J[0].mean(),mean_nis=J.mean(),last_nis=J[-1].mean(),mean_scalar=A.mean(),used_scalar=A[~D].mean(),
                reject_pct=D.mean()*100,missed_bias_pct=100*(~D)[bad].mean() if bad.any() else np.nan,
                clean_lost_pct=100*D[~bad].mean())
            for i,k in enumerate(STEPS):
                timings.append(dict(case=case,method=policy,capture_ms=k*10,nis_prior=J[i].mean(),
                    mean_used_scalar=A[i][~D[i]].mean() if not D[i].all() else np.nan,reject_pct=D[i].mean()*100,
                    batch_ms=times[i]*1000))
        np.savez_compressed(out/(key+'.npz'),error_mm=err,nees=nees,rejected=D,nis9=J,nis1=A,
            final_root=x.root,final_p=x.p,final_r=x.r)
        rows.append(rec)
        samples.append(pd.DataFrame(dict(case=case,method=policy,draw=np.arange(n),peak_mm=peak,nees=nees,
            tip_slots20=(err<=20).sum(0),peak_at=1500+10*err.argmax(0))))
        print(key, *(round(float(rec[k]),3) for k in ['median_mm','p95_mm','pass20','mean_nees','ellipsoid95']),flush=True)
    savecase('none','none',cases['clear'])
    for label,excess in cases.items():
        for policy in STRATEGIES:
            savecase(label,policy,excess)
            for ref in ['none-none',label+'-plain']:
                if policy=='plain' and ref.endswith('plain'):continue
                paired.append(dict(test=label+'-'+policy,reference=ref,**bootstrap(data[label+'-'+policy],data[ref])))
    savecase('clear','overconfident',cases['clear'],.02)
    np.testing.assert_allclose(data['clear-oracle'],data['clear-plain'],rtol=0,atol=0)
    pd.DataFrame(rows).to_csv(out/'summary.csv',index=False)
    pd.concat(samples).to_csv(out/'draws.csv',index=False)
    pd.DataFrame(timings).to_csv(out/'bursts.csv',index=False)
    pd.DataFrame(paired).to_csv(out/'paired.csv',index=False)
    print(pd.DataFrame(rows).round(3).to_string(index=False))
if __name__=='__main__':
    out=folder('clusters')
    example(out)
    diagnose(out)
