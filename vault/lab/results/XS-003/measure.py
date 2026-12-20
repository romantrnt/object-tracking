"""Read raw, frozen detections. Fit on decoded symbols only. Score without feeding truth into either estimator."""
from pathlib import Path
import sys,os,re,shutil,time,datetime,json
from collections import Counter,defaultdict
import cv2 as cv
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import ROOT,TIP,hit,norm,sha,dump,get
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'paired'))
from room import truth,IDS
cv.setNumThreads(1)
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]]) # world to camera, square to body
def square(mm):
    return np.array([[-1.,1,0],[1,1,0],[1,-1,0],[-1,-1,0]])*(mm/2000)
def camera(scale):
    return np.array([[900.*scale,0,(1024*scale-1)/2],[0,900.*scale,(576*scale-1)/2],[0,0,1.]])
def origin(x):return np.array([x,0.,1.5])
def room_pose(rv,t,x):
    return C.T@t.reshape(3)+origin(x),C.T@cv.Rodrigues(rv)[0]@C.T
def mono(P,K,q,x=5,flag=cv.SOLVEPNP_IPPE_SQUARE):
    candidates=[]
    try:
        ok,rv,t,*_=cv.solvePnPGeneric(P,q,K,None,flags=flag)
    except cv.error:
        return []
    if not ok:return []
    for r,z in zip(rv,t):
        if not np.isfinite(r).all() or not np.isfinite(z).all() or z[2,0]<=0:continue
        proj=cv.projectPoints(P,r,z,K,None)[0].reshape(-1,2)
        rms=np.sqrt(np.mean(norm(proj-q)**2))
        candidates.append((rms,*room_pose(r,z,x)))
    return sorted(candidates,key=lambda c:c[0])
def triangulate(K,left,right,width):
    """Rectified two-view rays. Keep all four positive disparities, fit a rigid transform with det(R)=1."""
    d=left[:,0]-right[:,0]
    if np.min(d)<=1e-8:return
    z=width*K[0,0]/d
    p=np.column_stack([left[:,0],(left[:,1]+right[:,1])*.5,np.ones(len(d))])
    return p@np.linalg.inv(K).T*z[:,None]
def stereo(P,K,left,right,x1=4.,x2=6.,steps=7):
    """Pose of one square in the left camera. A fixed baseline, no camera parameters fitted."""
    A=triangulate(K,left,right,x2-x1)
    if A is None:return
    t=np.mean(A,0)
    a,_,b=np.linalg.svd((A-t).T@P)
    R=a@np.diag([1,1,np.linalg.det(a@b)])@b
    w=cv.Rodrigues(R)[0].ravel()
    best=None
    for j in range(steps+1):
        if t[2]<=0:break
        u,H=cv.projectPoints(P,w,t,K,None)
        v,J=cv.projectPoints(P,w,t-[x2-x1,0.,0.],K,None)
        residual=np.r_[(left-u.reshape(-1,2)).ravel(),(right-v.reshape(-1,2)).ravel()]
        rms=np.sqrt(residual@residual/8.)
        if not np.isfinite(rms) or (best and rms>best[0]+1.e-10):break
        best=(rms,w.copy(),t.copy())
        if j>=steps or rms<1.e-10:break
        delta=np.linalg.lstsq(np.vstack((H[:,:6],J[:,:6])),residual,rcond=1.e-10)[0]
        if np.linalg.norm(delta)<1.e-10:break
        w+=delta[:3];t+=delta[3:]
    if best is not None:return (best[0],*room_pose(best[1],best[2],x1))
def geometry(p,r):
    a=r[:,1];tip=p+r@TIP
    return a,tip,hit(tip,a)
def difference(y,p,R):
    a,t,q=geometry(p,R)
    b,u,v=geometry(*y)
    return dict(centre_mm=norm(p-y[0])*1e3,tip_mm=norm(t-u)*1e3,wall_mm=norm(q-v)*1e3,
                angle_deg=np.rad2deg(Rotation.from_matrix(R.T@y[1]).magnitude()),
                axis_deg=np.rad2deg(np.arctan2(norm(np.cross(a,b)),a@b)))
def verify():
    """Includes camera-frame sign, winding, no disparity, wrong binding and a swap undetectable by residual."""
    forms=[];K=camera(2);P=square(60)
    for d in IDS:
        y=truth(d,shift=2)
        for k in (22,42,102,262,602):
            p,R=y['p'][k],y['r'][k]
            loc=p+(P@C.T)@R.T
            def project(x):
                px=(loc-origin(x))@C.T@K.T
                return np.ascontiguousarray(px[:,:2]/px[:,2:])
            l,r,m=map(project,[4,6,5])
            assert stereo(P,K,r,l) is None and stereo(P,K,l,l) is None
            trial=stereo(P,K,l,r)
            for row in (mono(P,K,m)[0],mono(P,K,m,flag=cv.SOLVEPNP_SQPNP)[0],trial):
                e=difference((p,R),*row[1:])
                forms.append([row[0],*e.values()])
            other=truth(IDS[1-IDS.index(d)],shift=2)
            assert trial[0]<1e-8 and difference((other['p'][k],other['r'][k]),*trial[1:])['centre_mm']>400
    mx=np.max(forms,axis=0)
    print('Ideal projection round trip max RMS px, centre/tip/wall mm, attitude/axis deg:',mx,flush=True)
    assert mx[1]<1e-3 and mx[3]<.05 and mx[4]<.001
    return mx
corners=['u'+str(i) for i in range(8)]
def extract(row):
    return np.array([getattr(row,k) for k in corners],dtype=float).reshape(4,2)
def decode(setup,files,K,P,label):
    """Solve without loading the scoring reference, counting duplicates as unavailable."""
    frames=pd.read_csv(files/(label+'-frames.csv'))
    det=pd.read_csv(files/(label+'-detected.csv'))
    ticks=setup['shots']
    codes=setup['id_map']
    if 'sha256' in frames:
        assert all(frames.groupby(['camera','tick'])['sha256'].nunique()==1)
        assert frames.sha256.str.fullmatch('[0-9a-f]{64}').all()
    else:
        # The earlier calibration probe predates per-frame hashes.
        assert files.name=='MI-check' and ticks==[22,42,102]
    assert len(set(codes.values()))==len(codes)==2
    for method,events in frames.groupby('method'):
        assert len(events)==3*len(ticks)==len(events.drop_duplicates(['camera','tick']))
        hits=det[det.method==method]
        assert len(hits)==events['count'].sum()
        buckets=defaultdict(list)
        for row in hits.itertuples(index=False):buckets[row.camera,row.tick,row.code].append(extract(row))
        def fetch(cam,k,id):
            items=buckets.get((cam,k,codes[id]),[])
            return items[0] if len(items)==1 else None
        trace=dict(method=method,calls=len(events),p50_ms=events.ms.median(),p95_ms=events.ms.quantile(.95),
                   detections=len(hits),unknown=int((~hits.code.isin(codes.values())).sum()),duplicates=sum(len(v)>1 for v in buckets.values()))
        results=[]
        for id in IDS:
            for k in ticks:
                left,q,right=[fetch(cam,k,id) for cam in (4,5,6)]
                solutions={}
                if q is not None:
                    solutions['ippe']=mono(P,K,q)
                    solutions['sqpnp']=mono(P,K,q,flag=cv.SOLVEPNP_SQPNP)
                if left is not None and right is not None:
                    s=stereo(P,K,left,right)
                    if s is not None:solutions['stereo']=[s]
                for mode in ('ippe','sqpnp','stereo'):
                    options=solutions.get(mode,[])
                    cams=[(4,left),(6,right)] if mode=='stereo' else [(5,q)]
                    results.append((id,k,mode,cams,options))
        yield trace,results
def evaluate(setup,files,label,params):
    K=camera(params['scale']);P=square(params['side_mm'])
    # Finish inference before inspecting either exposure labels or physical trajectories.
    decoded=list(decode(setup,files,K,P,label))
    truth_points=pd.read_csv(files/(label+'-reference.csv'))
    corners_at={(r.camera,r.tick,r.device_id):extract(r) for r in truth_points.itertuples(index=False)}
    g={d:truth(d,shift=setup['shift_ticks']) for d in IDS}
    rows=[];timings=[]
    for trace,results in decoded:
        timings.append({**params,**trace})
        for d,k,mode,cams,options in results:
            rec={**params,'method':trace['method'],'solver':mode,'device_id':d,'tick':k,
                 'coded':all(a is not None for _,a in cams),'pose':bool(options)}
            rows.append(rec)
            if rec['coded']:
                # Diagnostic only. Near/coincident centroids can be ambiguous to this nearest-footprint score.
                own=[];nearest=[];radii=[]
                for x,q in cams:
                    px=corners_at[x,k,d]
                    residual={z:np.sqrt(np.mean(norm(q-corners_at[x,k,z])**2)) for z in IDS}
                    own.append(residual[d]);nearest.append(min(residual,key=residual.get)==d)
                    radii.append(norm(px-np.roll(px,1,axis=0)).mean())
                rec.update(side_px=min(radii),corner_px=max(own),nearer_other=not all(nearest))
            if options:
                residual,p,r=options[0]
                ref=(g[d]['p'][k],g[d]['r'][k])
                rec.update(rms_px=residual,**difference(ref,p,r))
                if len(options)>=2:
                    other=options[1];dist=difference((p,r),*other[1:])
                    rec.update(second_gap_px=other[0]-residual,axis_split_deg=dist['axis_deg'],wall_split_mm=dist['wall_mm'])
                rec.update(**{'p'+str(i):z for i,z in enumerate(p)},**{'q'+str(i):z for i,z in enumerate(Rotation.from_matrix(r).as_quat())})
    return pd.DataFrame(rows),pd.DataFrame(timings)
group=['scale','side_mm','shutter_ms','family','method','solver','device_id']
def scores(data):
    out=[]
    for keys,subset in data.groupby(group):
        for rule in ('all','half-pixel'):
            x=subset[subset.pose if rule=='all' else subset.pose & (subset.rms_px<=.5)]
            ok=(x.centre_mm<=20)&(x.tip_mm<=20)&(x.wall_mm<=50)
            result=dict(zip(group,keys))
            result.update(rule=rule,n=len(subset),coded=int(subset.coded.sum()),pose=len(x),hit=x.wall_mm.count(),
                     xyz20=(x.centre_mm<=20).sum(),tip20=(x.tip_mm<=20).sum(),wall50=(x.wall_mm<=50).sum(),
                     joint=int(ok.sum()),other_footprint=(x.nearer_other==True).sum(),
                     split=((x.second_gap_px<.1)&(x.axis_split_deg>5)).sum())
            for k in ('corner_px','rms_px','centre_mm','tip_mm','wall_mm','angle_deg','axis_deg'):
                for name,frac in [('p50',.5),('p95',.95),('peak',1.)]:
                    result[k+'_'+name]=x[k].quantile(frac)
            out.append(result)
    return pd.DataFrame(out)
def execute(src,dest,partial=False):
    t=time.monotonic()
    mx=verify()
    setup=get(src/'setup.json')
    if not partial:
        manifest=get(src/'manifest.json')
        for k,h in manifest.items():assert sha(src/k)==h,k
    completed={};calc=[];timings=[]
    for item in setup['scenarios']:
        scale,w,ms,fam=item;stem=f's{scale}-{w}-{ms}-{fam}'
        files=[src/(stem+'-'+s+'.csv') for s in ['detected','frames','reference']]
        if partial and not all(f.is_file() for f in files):continue
        completed.update({p.name:sha(p) for p in files})
        detail,apptime=evaluate(setup,src,stem,dict(scale=scale,side_mm=w,shutter_ms=ms,family=fam))
        for p in files:assert sha(p)==completed[p.name]
        calc.append(detail);timings.append(apptime)
        print(stem,len(detail),int(detail.pose.sum()),round(time.monotonic()-t,2),flush=True)
    table=pd.concat(calc,ignore_index=True)
    tables=scores(table)
    dest.mkdir(parents=True,exist_ok=False)
    dump(dest/'layout.json',dict(source=src.name,manifest=sha(src/'manifest.json') if not partial else None,input_hashes=completed,
       control_max=mx,run=datetime.datetime.now(datetime.timezone.utc).isoformat(),opencv=cv.__version__,
       conventions='Each device and timestamp requested exactly once per method. Central camera IPPE or SQPnP. Outer pair rectified rigid fit and joint reprojection. No temporal prior or extrapolation.',
       budget='Simultaneous cameras share no pose estimate. Centre-only uses one image, outer pair uses two. Equal input for both one-camera solvers.',
       exposure='Physical reference labels used only after all fits for each setup. Finite-wall errors condition on an intersection. Counts always use all requested frames.'))
    def save(f,n):
        f.to_csv(dest/n,index=False,float_format='%.12g',compression=dict(method='gzip',mtime=0,compresslevel=5) if n.endswith('.gz') else None)
    save(table,'poses.csv.gz');save(tables,'scores.csv');save(pd.concat(timings),'load.csv')
    shutil.copyfile(Path(__file__),dest/'measure.py')
    dump(dest/'manifest.json',{f.name:sha(f) for f in dest.iterdir() if f.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'),len(table),len(tables))
if __name__=='__main__':
    if len(sys.argv)==1:verify()
    else:
        a,b=sys.argv[1:3]
        assert re.fullmatch('MI-[A-Za-z0-9-]+',a) and re.fullmatch('MG-[A-Za-z0-9-]+',b)
        src=ROOT/'runs'/a
        if not src.is_dir():src=ROOT/'results'/a
        execute(src,ROOT/'runs'/b,'--partial' in sys.argv)
