"""Isolate the viewpoint effect with the same estimator, initialization and scalar budget.
Raw centroids use a fixed simulated rail. Camera numbers in CSV are zero based.
"""
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from camera import Camera
from pixels import model,fixtures,lens_models
from pnp_pair import stats,SEED
from common import *
def solve(y,m,local,cams):
    # Trust region through adaptive diagonal damping, same angular coordinates and pixel likelihood.
    n=len(y)
    p=np.tile([5.,5.,1.5],(n,1))
    r=np.tile(np.eye(3),(n,1,1))
    lm=np.full(n,.001)
    frozen=np.zeros(n,bool)
    steps=np.zeros(n,int)
    for iteration in range(45):
        pred,J=model(p,r,local,cams)
        J=(J*m[...,None,None]).reshape(n,-1,6)
        e=((y-pred)*m[...,None]).reshape(n,-1,1)
        a=tr(J)@J
        b=tr(J)@e
        dx=np.linalg.solve(a+lm[:,None,None]*(np.eye(6)*a+1e-7*np.eye(6)),b)[...,0]
        dx/=np.maximum(np.maximum(norm(dx[:,:3])/.45,norm(dx[:,3:])/.35),1.)[:,None]
        pn=p+dx[:,:3]
        rn=r@Rotation.from_rotvec(dx[:,3:]).as_matrix()
        after,_=model(pn,rn,local,cams)
        future=(((y-after)*m[...,None])**2).sum((1,2,3))
        improve=(future<=(e**2).sum((1,2))+1e-12)&(~frozen)
        steps[~frozen]=iteration+1
        p[improve]=pn[improve]
        r[improve]=rn[improve]
        frozen|=improve&(norm(dx)<1e-7)&(lm<1.)
        lm=np.where(improve,lm*.25,lm*5).clip(1e-10,1000.)
        if frozen.all():break
    pred,J=model(p,r,local,cams)
    rms=np.sqrt((((y-pred)*m[...,None])**2).sum((1,2,3))/m.sum((1,2)))
    J=(J*m[...,None,None]).reshape(n,-1,6)
    P=np.linalg.inv(tr(J)@J)*.18**2
    B=np.concatenate([np.broadcast_to(np.eye(3),r.shape),-r@skew(TIP)],axis=-1)
    p3=3e3*np.sqrt(np.linalg.eigvalsh(B@P@tr(B))[:,-1])
    return p,r,rms,frozen,steps,p3

def check_one(y,m,local,cams,p,r):
    # Independent slow control in global Rodrigues coordinates and per-camera calls.
    def unpack(x):return x[:3],Rotation.from_rotvec(x[3:]).as_matrix()
    def error(x):
        pos,rot=unpack(x)
        a=pos+local@rot.T
        return np.concatenate([(c.project(a[mask])[0]-uv[mask]).ravel() for c,mask,uv in zip(cams,m.T,y.transpose(1,0,2))])
    z=least_squares(error,[5.,5.,1.5,0.,0.,0.],xtol=1e-12,ftol=1e-12,gtol=1e-11)
    x,w=unpack(z.x)
    est=np.r_[p,Rotation.from_matrix(r).as_rotvec()]
    return norm(p+r@TIP-x-w@TIP)*1000,norm(error(est))-norm(z.fun),z.nfev
def study():
    out=folder('pnp')
    t,gp,gr,_,local,*_=fixtures()
    raw=np.load(RUN/'camera/centroids.npz')
    fit=lens_models()
    raw_c=np.load(RUN/'camera/calibration.npz')
    truth=[Camera(raw_c['K_gold'],raw_c['D_gold'],C,a) for C,a in zip(raw_c['C_gold'],raw_c['a_gold_m'])]
    shifted=[Camera(c.K,c.D,c.C,c.a+[.03,0,0]) for c in fit]
    rng=np.random.default_rng(SEED)
    extra=raw['uv_gold_px']+rng.normal(0,.18,size=raw['uv_px'].shape)
    v=raw['visible'];base=raw['uv_px']
    check=[];allrows=[]
    for label,j,k in [('repeat2',2,2),('repeat3',3,3),('repeat6',6,6),('vertical',2,6),('across',2,3),('diagonal',3,6),
                      ('grip2',2,3),('grip4',2,3)]:
        ids=[j,k] if label!='grip4' else [2,3,6,7]
        mask=v[:,:,ids].copy()
        y=base[:,:,ids].copy()
        if j==k:y[:,:,1]=extra[:,:,k]
        if label.startswith('grip'):mask&=raw['grip_free'][None,:,None]
        assert np.unique(mask.sum((1,2))).size==1
        count=mask[0].sum()
        assert count==(5 if label=='grip2' else 8)
        for cal,cc in [('exact',truth),('fitted',fit),('shifted',shifted)]:
            cams=[cc[x] for x in ids]
            p,r,rms,ok,steps,p3=solve(y,mask,local,cams)
            st=stats(p,r,gp,gr)
            if cal=='fitted':
                for a in np.arange(0,len(t),30):
                    dev,loss,n=check_one(y[a],mask[a],local,cams,p[a],r[a])
                    check.append(dict(layout=label,frame=a,tip_diff_mm=dev,rms_norm_diff_px=loss,nfev=n,valid=ok[a]))
            allrows.append(pd.DataFrame(dict(layout=label,cal=cal,frame=np.arange(len(t)),time_s=t,observations=count,
                rms_px=rms,solved=ok,iterations=steps,three_sigma_mm=p3,**st)))
    results=pd.concat(allrows,ignore_index=True)
    results['gate']=results.solved&(results.rms_px<.55)&(results.three_sigma_mm<=20.)
    results.to_csv(out/'leverage.csv.gz',index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})
    statsrows=[]
    for (label,cal),d in results.groupby(['layout','cal']):
        good=d[d.solved]
        kept=d[d.gate]
        statsrows.append(dict(layout=label,cal=cal,n=int(d.observations.median()),solved=len(good),
            tip95_mm=good.tip_mm.quantile(.95),peak_mm=good.tip_mm.max(),bad20=(good.tip_mm>20).sum(),
            wall95_mm=good.wall_mm.quantile(.95),wall50=(good.wall_mm<=50).sum(),missing=good.wall_mm.isna().sum(),
            pixel95=good.rms_px.quantile(.95),bound95_mm=good.three_sigma_mm.quantile(.95),
            kept=len(kept),kept_bad20=(kept.tip_mm>20).sum()))
    q=pd.DataFrame(statsrows);q.to_csv(out/'leverage-summary.csv',index=False)
    checks=pd.DataFrame(check)
    checks.to_csv(out/'leverage-check.csv',index=False)
    print(q.round(4).to_string(index=False))
    print(checks.groupby('layout').agg(max_mm=('tip_diff_mm','max'),max_deviation_px=('rms_norm_diff_px','max'),min_dev=('rms_norm_diff_px','min')))
    dump(out/'leverage.json',dict(cameras='0-indexed',iteration_limit=45,step_tolerance=1e-7,
        initial='Room centre, identity, no tracking prior',noise_px=.18,seed=SEED,input='camera/centroids.npz',
        control='Paired visible LEDs with fitted Brown-Conrady model, eight image points. Repeats draw independent noise at the same instant. Grip2 has only five.',
        confound='Visible label sets can differ. Use paired-summary for the common-four test.',
        gate='Local three times the largest directional tip standard deviation under independent pixels and fixed camera parameters. Diagnostic only.'))
if __name__=='__main__':study()
