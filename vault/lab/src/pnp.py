"""A solver-level control on common monocular 2D–3D correspondences.
The ArUco detector, motion compensation, queueing policy and fusion are outside this experiment.
"""
import io,contextlib,itertools
from pixels import lens_models,fixtures
from common import *
import cv2 as cv
import pandas as pd
from dpoint_solver import solve_pnp
from scipy.spatial.transform import Rotation
SEED=671135
START=2.
STOP=3.
RMS=.55
def fit(obj,img,cam,prev):
    buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            ok,w,x=solve_pnp(prev is not None,*(prev or (None,None)),obj,img,cam.K,cam.D)
        stage='cold' if prev is None else 'fallback' if buf.getvalue() else 'refine'
        if not ok or not (np.isfinite(w).all() and np.isfinite(x).all()):return None,stage
        r=cv.Rodrigues(w)[0]
        p=x.ravel()
        pred=cv.projectPoints(obj,w,x,cam.K,cam.D)[0].reshape(-1,2)
        e=np.sqrt((norm(pred-img)**2).mean())
        if not np.isfinite(e):return None,'invalid'
        return (w,x,e,r,p),stage
    except cv.error:
        return None,'opencv'
def poses(cam,ids,local,uv,prev,gp,gr):
    obj=np.ascontiguousarray(local[ids],dtype='float64')
    est,stage=fit(obj,np.ascontiguousarray(uv,dtype='float64'),cam,prev)
    base=dict(stage=stage,returned=est is not None,front=False,rms_px=np.nan,
        pos_mm=np.nan,tip_mm=np.nan,attitude_deg=np.nan,axis_deg=np.nan,wall_mm=np.nan)
    if est is None:return None,base
    w,x,e,r,p=est
    front=((obj@r.T+p)[:,2]>.0).all()
    wp=cam.C.T@p+cam.a
    wr=cam.C.T@r
    tip=wp+wr@TIP
    gt=gp+gr@TIP
    rep=hit(tip,wr[:,1]);wall=hit(gt,gr[:,1])
    assert np.isfinite(wall).all()
    base.update(front=front,rms_px=e,pos_mm=norm(wp-gp)*1000,tip_mm=norm(tip-gt)*1000,
        attitude_deg=np.rad2deg(Rotation.from_matrix(gr.T@wr).magnitude()),
        axis_deg=np.rad2deg(np.arccos(np.clip(wr[:,1]@gr[:,1],-1.,1.))),wall_mm=1000*norm(rep-wall))
    return (w,x),base
def experiment():
    cv.setNumThreads(1)
    out=folder('pnp')
    raw=np.load(RUN/'camera/centroids.npz')
    t,gp,gr,axis,local,*_=fixtures()
    rng=np.random.default_rng(SEED)
    v=raw['visible'];u=raw['uv_px']
    lens=lens_models()
    assert np.allclose(t,raw['time_s'])
    rows=[];support=[]
    for label,mask in [('open',raw['inside']&(raw['emission_cosine']>.05)),('screen',v),('grip',v&raw['grip_free'][None,:,None])]:
        for l,epoch in enumerate(t):
            for j in range(mask.shape[-1]):
                n=int(mask[l,:,j].sum())
                support.append((label,epoch,j,n,n>=4))
    pd.DataFrame(support,columns='case time_s camera n possible'.split()).to_csv(out/'support.csv',index=False)
    # All 601x9 requests remain in support. Reproduce only the common eligible set.
    for j,cam in enumerate(lens):
        priors={}
        for k,epoch in enumerate(t):
            ids=np.flatnonzero(v[k,:,j])
            if len(ids)<4:
                priors.clear()
                continue
            y=u[k,ids,j,:]
            pair=np.array(list(itertools.combinations(range(len(ids)),2)))
            spacing=norm(y[pair[:,0]]-y[pair[:,1]])
            choices={'clean':None,'uniform':rng.integers(len(pair)),'closest':np.argmin(spacing)}
            for what,n in choices.items():
                active=START<=epoch<STOP and n is not None
                img=y.copy();a=b=-1
                if active:
                    a,b=pair[n];img[[a,b]]=img[[b,a]]
                for method in ['sq','vvs']:
                    before=priors.get((what,method))
                    guess,d=poses(cam,ids,local,img,before,gp[k],gr[k])
                    # Separate stream per schedule. Post-filters never alter that stream.
                    if method=='vvs':priors[(what,method)]=guess
                    rows.append(dict(time_s=epoch,frame=k,camera=j,case=what,method=method,
                        phase='fault' if START<=epoch<STOP else 'before' if epoch<START else 'after',
                        n=len(ids),visible=sum(1<<int(ii) for ii in ids),pair_a=int(ids[a]) if active else -1,
                        pair_b=int(ids[b]) if active else -1,separation_px=spacing[n] if active else np.nan,
                        **d))
    frame=pd.DataFrame(rows)
    frame.to_csv(out/'frames.csv.gz',index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})
    frame['unfiltered']=frame.returned
    for flag,bound in [('positive',np.inf),('three',3.),('tight',RMS)]:
        frame[flag]=frame.front&(frame.rms_px<bound)
    stats=[]
    for (what,m,span),f in frame.groupby(['case','method','phase']):
        time=t[(t<START) if span=='before' else (t>=STOP) if span=='after' else ((t>=START)&(t<STOP))]
        for g in ['unfiltered','positive','three','tight']:
            sub=f[f[g]]
            stats.append(dict(case=what,method=m,phase=span,guard=g,requested=len(time)*len(lens),eligible=len(f),
                refined=(f.stage=='refine').sum(),fallback=(f.stage=='fallback').sum(),issued=len(sub),suppressed=len(f)-len(sub),
                behind=(~sub.front).sum(),bad_tip=(sub.tip_mm>20).sum(),ok_tip=(sub.tip_mm<=20).sum(),
                bad_centre=(sub.pos_mm>20).sum(),tip_p50_mm=sub.tip_mm.median(),tip_p95_mm=sub.tip_mm.quantile(.95),
                max_mm=sub.tip_mm.max(),attitude_p95_deg=sub.attitude_deg.quantile(.95),miss_wall=sub.wall_mm.isna().sum(),
                wall50=(sub.wall_mm<=50).sum()))
    stats=pd.DataFrame(stats)
    stats.to_csv(out/'results.csv',index=False)
    print(stats.query('phase=="fault" and guard!="positive"').round(2).to_string(index=False))
    # Pre-intervention identical streams. After the intervention, only a warm start can carry the fault.
    a=frame[frame.phase=='before'].groupby(['method','camera','frame']).tip_mm
    assert (a.nunique(dropna=False)==1).all()
    q=frame[(frame.method=='sq')&(frame.phase=='after')].groupby(['camera','frame']).tip_mm
    assert (q.nunique(dropna=False)==1).all()
    dump(out/'design.json',dict(seed=SEED,camera_seed=440719,fault_s=[START,STOP],last_exclusive=True,
        minimum=4,comparison='Identical single-view pixels at 100 Hz. VVS from previous returned pose or SQPnP on fallback. SQPnP also used for the cold control.',
        pairs='One uniform or closest visible image pair at every eligible fault slot. Pair may change with time. No pixel jitter added here.',
        post='Positive marker depths with optional RMS under 3 or 0.55 px. No feedback to priors.',
        version=cv.__version__,source='https://github.com/Jcparkyn/dpoint/blob/a108c19b9b240c1531b2d30ed47ba18bc604862e/python/app/marker_tracker.py#L150-L194',
        limits='LED centroids from synthetic rail. No original fiducial corners, detector, rolling shutter, application, fusion or timing.'))
if __name__=='__main__':experiment()
