"""Two independent exposures versus two perspectives at the same instant.
Only four common labels. The source image noise and survey are retained.
"""
import itertools
import pandas as pd
import cv2 as cv
from common import *
from pixels import lens_models,fixtures,triangulate,rigid,optimize,model
SEED=706352
SUBS=list(itertools.combinations(range(4),2))
def orders():
    x=np.arange(4)
    return np.stack([x]+[np.where(x==a,b,np.where(x==b,a,x)) for a,b in SUBS])
def stats(p,r,gp,gr):
    t=p+r@TIP
    true=gp+gr@TIP
    a=1000*norm(p-gp);b=1000*norm(t-true);c=1000*norm(hit(t,r[...,1])-hit(true,gr[...,1]))
    return dict(centre_mm=a,tip_mm=b,wall_mm=c)
def mono(img,loc,c):
    # For repeated views of the same marker the mean is a sufficient statistic under iid Gaussian pixel noise.
    ps=[];rs=[]
    for v in img.mean(2):
        ok,w,x=cv.solvePnP(loc,np.ascontiguousarray(v),c.K,c.D,flags=cv.SOLVEPNP_SQPNP)
        if not ok:raise ValueError('no cold solution')
        w,x=cv.solvePnPRefineVVS(loc,np.ascontiguousarray(v),c.K,c.D,w,x)
        ps.append(c.C.T@x.ravel()+c.a);rs.append(c.C.T@cv.Rodrigues(w)[0])
    p=np.stack(ps);r=np.stack(rs)
    uv,_=model(p,r,loc,[c,c])
    return p,r,np.sqrt((norm(uv-img)**2).mean((1,2)))
def stereo(y,loc,cams):
    valid=np.ones(y.shape[:-1],bool)
    xyz,good=triangulate(y,valid,cams)
    p,r,_,ok=rigid(xyz,good,loc)
    assert ok.all() and good.all()
    p,r,cost,cond=optimize(y,valid,loc,cams,p,r)
    return p,r,cost[:,-1]
def alternatives(y,loc,cams):
    """19 hypotheses. Score after triangulation and proper rigid fit. No optimizer on rejected hypotheses."""
    swaps=orders()
    labels=[(0,0)]+[(j,k) for i in range(1,7) for (j,k) in ((i,0),(0,i),(i,i))]
    v=np.stack([np.stack([y[:,swaps[a],0],y[:,swaps[b],1]],axis=2) for a,b in labels])
    x=v.reshape(-1,4,2,2)
    xyz,good=triangulate(x,np.ones(x.shape[:-1],bool),cams)
    p,r,rms,ok=rigid(xyz,good,loc)
    uv,_=model(p,r,loc,cams)
    score=np.where(ok&good.all(1),np.sqrt((norm(uv-x)**2).mean((1,2))),np.inf).reshape(len(labels),-1)
    idx=np.argsort(score,axis=0)
    one,two=np.take_along_axis(score,idx[:2],axis=0)
    keep=(one<.8)&(one<.6*two)
    picked=v[idx[0],np.arange(len(y))]
    return picked,np.array(labels)[idx[0]],one,two,keep,score[0]
def study():
    out=folder('pnp')
    t,gp,gr,_,local,*_=fixtures()
    raw=np.load(RUN/'camera/centroids.npz')
    openmask=raw['inside']&(raw['emission_cosine']>.05)
    visible=raw['visible']
    cameras=lens_models()
    rng=np.random.default_rng(SEED)
    extra=raw['uv_gold_px']+rng.normal(0,.18,size=raw['uv_px'].shape)
    frames=[];faults=[]
    for j,k in itertools.combinations(range(len(cameras)),2):
        # Determine eligibility by the open mask. Record the smaller screened subset for each slot.
        common=openmask[:,:,j]&openmask[:,:,k]
        idx=np.flatnonzero(common.sum(1)>=4)
        if not len(idx):continue
        ids=np.flatnonzero(common[idx[0]])
        assert (common[idx]==common[idx[0]]).all() and len(ids)==4
        both=visible[idx,:,j][:,ids].all(1)&visible[idx,:,k][:,ids].all(1)
        pair=f'{j}-{k}'
        cams=[cameras[j],cameras[k]]
        loc=local[ids]
        pix=raw['uv_px'][idx][:,ids][:,:,[j,k]]
        head=dict(pair=pair,frame=idx,t=t[idx],screen=both,ids='.'.join(map(str,ids)))
        for m,(a,c) in enumerate(zip((j,k),cams)):
            z=np.stack([pix[:,:,m],extra[idx,:,a][:,ids]],axis=2)
            p,r,e=mono(z,loc,c)
            frames.append(pd.DataFrame(dict(**head,solver=f'repeat{m}',rms_px=e,**stats(p,r,gp[idx],gr[idx]))))
        p,r,e=stereo(pix,loc,cams)
        frames.append(pd.DataFrame(dict(**head,solver='stereo',rms_px=e,**stats(p,r,gp[idx],gr[idx]))))
        # Stress the common four in the exact same packet budget. One synthetic swap at every eligible frame.
        perm=orders()
        zero=np.zeros(len(idx),int)
        a=rng.integers(1,7,size=len(idx))
        b=(a-1+rng.integers(1,6,size=len(idx)))%6+1
        assert (a!=b).all()
        for fault,l0,l1 in [('clean',zero,zero),('one',a,zero),('shared',a,a),('different',a,b)]:
            y=np.stack([pix[np.arange(len(idx))[:,None],perm[l0],0],pix[np.arange(len(idx))[:,None],perm[l1],1]],axis=2)
            best,lab,rms,next_rms,issue,uncorrected=alternatives(y,loc,cams)
            right=(lab[:,0]==l0)&(lab[:,1]==l1)
            valid=np.flatnonzero(issue)
            errs={key:np.full(len(idx),np.nan) for key in ['centre_mm','tip_mm','wall_mm']}
            if len(valid):
                p,r,e=stereo(best[valid],loc,cams)
                for name,value in stats(p,r,gp[idx][valid],gr[idx][valid]).items():errs[name][valid]=value
            faults.append(pd.DataFrame(dict(**head,case=fault,first=l0,second=l1,selected0=lab[:,0],selected1=lab[:,1],
                best_px=rms,second_px=next_rms,plain_px=uncorrected,emit=issue,correct=right,**errs)))
    f=pd.concat(frames,ignore_index=True);g=pd.concat(faults,ignore_index=True)
    def store(df,n):df.to_csv(out/(n+'.csv.gz'),index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
    store(f,'paired');store(g,'repairs')
    comparison=[];repairs=[]
    for screen in [False,True]:
        a=f[f.screen] if screen else f
        b=g[g.screen] if screen else g
        for (pair,m),v in list(a.groupby(['pair','solver']))+[(('all',m),s) for m,s in a.groupby('solver')]:
            comparison.append(dict(screen=screen,pair=pair,solver=m,n=len(v),p50_mm=v.tip_mm.median(),p95_mm=v.tip_mm.quantile(.95),
                peak_mm=v.tip_mm.max(),wall95_mm=v.wall_mm.quantile(.95),wall50=(v.wall_mm<=50).sum(),bad=(v.tip_mm>20).sum(),
                pixel95=v.rms_px.quantile(.95)))
        for mode,v in b.groupby('case'):
            z=v[v.emit]
            repairs.append(dict(screen=screen,case=mode,n=len(v),plain08=(v.plain_px<.8).sum(),admitted=len(z),suppressed=len(v)-len(z),
                mislabel=(~z.correct).sum(),bad_tip=(z.tip_mm>20).sum(),ok20=(z.tip_mm<=20).sum(),ok50=(z.wall_mm<=50).sum(),
                p95_mm=z.tip_mm.quantile(.95),peak_mm=z.tip_mm.max()))
    d=pd.DataFrame(comparison);h=pd.DataFrame(repairs)
    print(d.round(4).to_string(index=False));print(h.round(4).to_string(index=False))
    d.to_csv(out/'paired-summary.csv',index=False)
    h.to_csv(out/'repair-summary.csv',index=False)
    dump(out/'paired.json',dict(seed=SEED,swap_order=orders(),origin='two views observing the same four IDs at one timestamp, or the first or second view sampled twice',
         masks='All eligible open pair-times. Screen subset reported separately. Camera IDs zero-based.',
         matching='Each condition uses 8 two-coordinate points. Extra instant repeat has independent pixel noise with identical calibration and pose.',
         search='Identity plus 6 swaps on either side or the same one on both. Pre-refinement RMS <0.8 px and better than 60% of second. All indices are local to the common 4.',
         limits='Optimistic independent repeat. Conditional on route and visibility. Repeated overlapping pair-times are correlated.'))
if __name__=='__main__':study()
