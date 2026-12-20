"""Equal-marginal 3D position controls. No runtime filter or physical device is assumed."""
from dataclasses import dataclass,asdict
from typing import Optional
import pandas as pd
from scipy.stats import chi2
from common import *

@dataclass(frozen=True)
class Pose:
    case:str
    origin:str='runtime'
    request_ms:Optional[float]=100.
    receipt_ms:float=100.
    draw_ms:float=110.
    valid_p:bool=True
    valid_q:bool=True
    tracked_p:Optional[bool]=True
    tracked_q:Optional[bool]=True
    optical_ms:Optional[float]=None
    covariance_bounded:bool=False
    independently_observed:bool=False
    connected:bool=True
    aligned:bool=True
    outside:bool=False
    frame_ok:bool=True
    unique:bool=True

def decide(p:Pose):
    # Component availability and paint are separate. Preview may use inferred values.
    preview_p=bool(p.connected and p.valid_p)
    preview_q=bool(p.connected and p.valid_q)
    valid=preview_p and preview_q
    dt=None if p.optical_ms is None or not p.aligned else p.draw_ms-p.optical_ms
    ok='pass'
    if not valid:ok='invalid_component'
    elif not p.frame_ok:ok='uncertain_frame'
    elif p.outside:ok='off_wall'
    elif not all(np.isfinite(x) for x in (p.request_ms,p.receipt_ms,p.draw_ms,p.optical_ms) if x is not None):ok='clock'
    elif not p.aligned:ok='clock'
    elif p.receipt_ms>p.draw_ms:ok='not_delivered'
    elif dt is not None and p.optical_ms>p.receipt_ms:ok='time_order'
    elif p.tracked_p is not True or p.tracked_q is not True:ok='untracked_or_unknown'
    elif dt is None:ok='unknown_optical_age'
    elif dt>30:ok='stale'
    elif not p.unique:ok='duplicate'
    elif not p.covariance_bounded:ok='unbounded'
    elif not p.independently_observed:ok='dependence_unresolved'
    independent_update=(ok=='pass' and p.origin=='calibrated_capture')
    # No standalone decision to paint. The downstream temporal and error checks remain mandatory.
    return dict(read_position=preview_p,read_orientation=preview_q,preview_ray=valid and p.frame_ok and not p.outside,
        optical_age_ms=dt,reason=ok,eligible_for_release_checks=ok=='pass',independent_update=independent_update)

def examples():
    from dataclasses import replace
    normal=Pose('runtime_at_query')
    raw=Pose('qualified',origin='calibrated_capture',request_ms=None,optical_ms=95.,covariance_bounded=True,independently_observed=True)
    return [normal,replace(normal,case='future_display',request_ms=120.),
        replace(normal,case='held_p',tracked_p=False),
        replace(normal,case='inertial_q_only',valid_p=False,tracked_p=False),
        replace(normal,case='no_q',valid_q=False,tracked_q=False),
        replace(normal,case='aggregate_pose',origin='aggregate',request_ms=None,tracked_p=None,tracked_q=None),
        replace(normal,case='known_age_unknown_covariance',optical_ms=95.),
        replace(normal,case='possibly_shared',optical_ms=95.,covariance_bounded=True),
        raw,replace(raw,case='late',optical_ms=79.),replace(raw,case='at_limit',optical_ms=80.),
        replace(raw,case='bad_clock',aligned=False),replace(raw,case='duplicate',unique=False),
        replace(raw,case='not_yet_available',receipt_ms=111.),replace(raw,case='future_capture',optical_ms=101.),
        replace(raw,case='reset',frame_ok=False),replace(raw,case='outside',outside=True),
        replace(raw,case='disconnected',connected=False)]

SEED=206173
N=8192
SIGMA=8.0 # mm per independent Cartesian component, one estimate
COUNTS=[1,2,4,8,16,32,60]
CONDITIONS={'independent':(0.,0.,0.),'serial':(.9,0.,0.),'shared':(.9,.6,0.),
    'copies':(1.,1.,0.),'offset':(.9,.6,30.)}
def correlation(n,rho,common):
    C=np.eye(n+1)
    j=np.arange(n)
    C[1:,1:]=rho**np.abs(j[:,None]-j[None,:])
    return common+(1-common)*C
def weights(C):
    n=len(C)
    flat=np.ones(n)/n
    ref=np.eye(1,n)[0]
    joint=None if C[0,1]==1 else np.linalg.solve(C,np.ones(n))
    if joint is None:joint=flat
    else:joint/=joint.sum()
    # For equal isotropic marginal covariances and equal weights, CI has the flat mean and retains one covariance.
    return {'hold':(ref,1.),'naive':(flat,1./n),'ci':(flat,1.),'joint':(joint,joint@C@joint)}
def simulate(rho,common,offset,draws):
    base,private,white=draws
    seq=white.copy()
    for j in range(1,len(seq)):
        seq[j]=rho*seq[j-1]+np.sqrt(1-rho**2)*white[j]
    truth=np.zeros(3)
    y=SIGMA*(np.sqrt(common)*base+np.sqrt(1-common)*np.concatenate([private,seq],axis=0))
    y[1:,:,0]+=offset
    return y-truth
def run():
    dest=folder('opaque')
    pd.DataFrame([{**asdict(p),**decide(p)} for p in examples()]).to_csv(dest/'policy.csv',index=False)
    rng=np.random.default_rng(SEED)
    draws=[rng.standard_normal((i,N,3)) for i in (1,1,max(COUNTS))]
    alpha=chi2.ppf(.95,3)
    results=[];traces={};meta={}
    low,high=chi2.ppf([.025,.975],3*N)/N
    for case,(rho,shared,bias) in CONDITIONS.items():
        z=simulate(rho,shared,bias,draws)
        traces[case+'_first16_mm']=z[:,:16]
        for k in COUNTS:
            C=correlation(k,rho,shared)
            for method,(w,var) in weights(C).items():
                error=np.tensordot(w,z[:k+1],axes=(0,0))
                d2=(error**2).sum(axis=1)
                actual=w@C@w
                nees=d2/(SIGMA**2*var)
                expected=(3*actual+(bias*sum(w[1:])/SIGMA)**2)/var
                if k==max(COUNTS):traces[case+'_'+method+'_mm']=error
                assert abs(nees.mean()-expected)<.06*expected
                results.append(dict(case=case,n_reports=k,method=method,rho=rho,shared_fraction=shared,bias_mm=bias,
                    assumed_axis_std_mm=SIGMA*np.sqrt(var),actual_axis_std_mm=SIGMA*np.sqrt(actual),
                    systematic_mm=bias*sum(w[1:]),rmse_mm=np.sqrt(d2.mean()),p95_mm=np.sqrt(np.quantile(d2,.95)),
                    below20=float((d2<=400).mean()),within_95=float((nees<=alpha).mean()),mean_nees=nees.mean(),
                    expected_nees=expected,independent_equiv=1/actual))
    table=pd.DataFrame(results)
    table.to_csv(dest/'controls.csv',index=False)
    np.savez_compressed(dest/'errors.npz',**traces)
    dump(dest/'model.json',dict(seed=SEED,draws=N,dimension=3,sigma_mm=SIGMA,reports=COUNTS,conditions=CONDITIONS,
        nees_acceptance=[low,high],radius_sq=alpha,clock_age_threshold_ms=30,
        effect='Static common truth, synthetic error in mm. Independent trials, same innovations paired across cases. No hardware inputs.'))
    print('3D mean NEES interval under independent Gaussian trials',low,high)
    print(table.query('n_reports==60')[['case','method','rmse_mm','below20','within_95','mean_nees','expected_nees','independent_equiv']].round(4).to_string(index=False))
if __name__=='__main__':run()
