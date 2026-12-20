"""Compare fixed bearing and range layouts using their actual projection Jacobians for a point."""
import itertools,numpy as np,pandas as pd
from common import RUN,NODES,unit,norm,tr,mv,dump,folder
from geometry import grid,PLANES,occulted,information
from navigation import bootstrap
PLANS={'two_bearings':([0,2],[]),'three_bearings':([0,1,2],[]),'hybrid':([0,2],[5,7]),'six_ranges':([],[0,1,2,3,5,7])}
CONDITIONS={'open':(False,.06,0.),'screen':(True,.06,0.),'shadow':(True,.06,.18),'finer':(False,.006,0.)}
def components(point,clear,plan):
    optical,radio=PLANS[plan]
    B=np.zeros_like(clear);D=np.zeros_like(clear)
    B[:,optical]=clear[:,optical]
    D[:,radio]=True
    return B,D
def bound(pos,clear,plan,sd):
    beta,distance=information(pos)
    b,d=components(pos,clear,plan)
    F=(beta*b[...,None,None]/1.e-6+distance*d[...,None,None]/sd**2).sum(1)
    s=np.linalg.eigvalsh(F)
    rank=(s>s[:,-1:]*1e-10).sum(1)
    ok=rank==3
    dev=np.full(len(pos),np.nan)
    dev[ok]=1.e3*np.sqrt((1/s[ok]).sum(1))
    return dev,rank
def solve(prior,mask,plan,obs,ranges,sd):
    # Build and solve the normal equations in a local Euclidean chart. No prior penalty.
    b,d=components(prior,mask,plan)
    p=prior.copy()
    G=np.eye(3)-obs[...,None]*obs[...,None,:]
    for j in range(14):
        delta=p[:,None]-NODES
        dist=norm(delta)
        direction=delta/dist[...,None]
        # Project transverse to each observed direction and whiten at the current depth.
        A=G*(b/np.maximum(.08,dist)**2*1e6)[...,None,None]
        J=direction*(d/sd)[...,None]
        F=A.sum(1)+tr(J)@J
        g=-(mv(A,delta).sum(1))+mv(tr(J),(ranges-dist)/sd)
        rank=np.linalg.eigvalsh(F)
        ok=rank[:,0]>1e-10*rank[:,-1]
        s=np.zeros_like(p)
        s[ok]=np.linalg.solve(F[ok],g[ok,:,None])[...,0]
        p+=s*np.minimum(1,.2/np.maximum(1e-10,norm(s)))[:,None]
    positive=((np.sum((p[:,None]-NODES)*obs,axis=-1)>0)|~b).all(1)
    valid=ok&(norm(s)<1.e-6)&positive
    p[~valid]=np.nan
    return p,2*b.sum(1)+d.sum(1),ok
def run():
    out=folder('diversity')
    pos=grid(np.arange(.125,3,.25))
    clear=~occulted(pos[:,None],NODES)
    free=~occulted(pos,pos)
    stats=[];volume={}
    for label,(screen,sd,bias) in CONDITIONS.items():
        if bias:continue
        keep=free if screen else np.ones(len(pos),bool)
        ok=clear if screen else np.ones_like(clear)
        for plan in PLANS:
            b,r=bound(pos[keep],ok[keep],plan,sd)
            name=label+'_'+plan;volume[name]=b
            stats.append([label,plan,len(r),sum(r<3),sum(b<=20),*np.nanpercentile(b,[50,95,99,100])])
    v=pd.DataFrame(stats,columns='condition plan points singular rms_under20 p50_mm p95_mm p99_mm worst_mm'.split())
    v.to_csv(out/'scalar-volume.csv',index=False)
    np.savez_compressed(out/'volume.npz',grid_m=pos,free=free,clear=clear,**volume)
    # Reuse the original bearing study input realization and add paired range noise.
    rng=np.random.default_rng(11623)
    axis=np.arange(.625,10,1.25)
    truth=np.tile(np.array(list(itertools.product(axis,axis,PLANES))),(32,1))
    prior=truth+.05*rng.standard_normal(truth.shape)
    u=unit(truth[:,None]-NODES)
    noise=rng.standard_normal(u.shape)
    obs=unit(u+.001*np.cross(u,np.cross(noise,u)))
    rf=np.random.default_rng(29701).standard_normal(u.shape[:2])
    ranges=norm(truth[:,None]-NODES)
    clear=~occulted(truth[:,None],NODES)
    assert (~occulted(truth,truth)).all()
    np.savez_compressed(out/'scalar-input.npz',truth=truth,prior=prior,bearing=obs,true_range=ranges,standard_range_noise=rf,screen_clear=clear)
    rows=[];samples={};comparisons=[]
    for label,(screen,sd,bias) in CONDITIONS.items():
        mask=clear if screen else np.ones_like(clear)
        measured=ranges+sd*rf+bias*(~clear)
        paired={}
        for plan in PLANS:
            x,c,rank=solve(prior,mask,plan,obs,measured,sd)
            e=norm(x-truth)*1e3
            valid=np.isfinite(e)
            key=label+'_'+plan
            samples[key]=x
            paired[plan]=e.reshape(32,-1)
            rows.append([label,plan,2*len(PLANS[plan][0])+len(PLANS[plan][1]),c.mean(),len(e),sum(~rank),sum(~valid),sum(e<=20),
                *np.nanpercentile(e,[50,95,99,100])])
        for other in ['two_bearings','three_bearings','six_ranges']:
            common=np.isfinite(paired[other])&np.isfinite(paired['hybrid'])
            def q(plan):return np.nanpercentile(np.where(common,paired[plan],np.nan),95,axis=1)
            comparisons.append(dict(condition=label,control=other,paired_hits=common.sum(),**bootstrap(q('hybrid'),q(other),29702)))
    trial=pd.DataFrame(rows,columns='condition plan scalars mean_observed sample_count rank_deficient missing pass_20 p50_mm p95_mm p99_mm worst_mm'.split())
    print(trial.round(3).to_string(index=False))
    trial.to_csv(out/'scalar-trials.csv',index=False)
    pd.DataFrame(comparisons).to_csv(out/'scalar-paired.csv',index=False)
    np.savez_compressed(out/'scalar-fit.npz',**samples)
    dump(out/'scalar-design.json',dict(angular_seed=11623,range_seed=29701,bootstrap_seed=29702,
        layouts_zero_based=PLANS,conditions_screen_sigma_bias_m=CONDITIONS,
        matter='Single point at the same physical location for all measurements. Two tangent dimensions per bearing, one scalar per range. Four-scalar two-bearing control. No roll or lever arm in this test.',
        timing='Synchronous static positions. Independent per-axis 50 mm initial guesses. No prior in the objective. The local basin and possible alternative roots remain limitations.',
        censoring='All requested positions in the denominator. Conditional errors for converged finite solves only. Three-dimensional information rank, final step below 1 micrometre and positive camera depths. Paired contrasts on the common finite subset per draw.',
        radio='Shadow is a deterministic +180 mm fault on the radio paths that intersect the optical screen. Neither radio transmission through cloth nor 6 mm single-shot accuracy has been measured.'))
if __name__=='__main__':run()
