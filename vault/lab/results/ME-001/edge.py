"""Independent port of the edge objective for a paired image benchmark.

Kallwies, Forkel and Wuensche, ICRA 2020, DOI 10.1109/ICRA40945.2020.9197427.
Reference implementation UniBwTAS/apriltags_tas at 7239eb7118bef66010659a36f913283f296b3bf9.
See TAS-LICENSE for the authors' terms. Use masks, an intensity ramp and four independent
line fits. Use one angle per unit normal and SciPy's least squares in place of ROS and Ceres.
This estimates the effect of the published objective, not the end-to-end system.
"""
from scipy.optimize import least_squares
import numpy as np
import cv2 as cv
from photo import ROOT,get,dump,sha,Path,pd,sys,time,re,datetime,timezone,shutil
def edge(image,offset,quad):
    planes=[];q=quad-offset
    for a,b in zip(q,np.roll(q,-1,axis=0)):
        dx,dy=b-a
        angle=np.arctan2(-dx,dy)
        mask=np.zeros_like(image)
        u,v=[tuple(np.floor(x+.5).astype(int)) for x in [a,b]]
        cv.line(mask,u,v,255,5)
        for k in [u,v]:cv.rectangle(mask,k,k,0,10)
        iy,ix=np.nonzero(mask)
        if len(iy)<4:return
        center=(a+b)*.5
        X=np.c_[ix,iy]-center
        intensity=image[iy,ix].astype(float)
        def residual(state):
            t,c=state
            z=X@np.array([np.cos(t),np.sin(t)])+c
            return 255.*np.clip(z+.5,0.,1.)-intensity
        result=least_squares(residual,[angle,0.],jac='3-point',max_nfev=100)
        t,c=result.x
        normal=np.array([np.cos(t),np.sin(t)])
        planes.append([*normal,c-center@normal])
    g=np.array(planes)
    L=np.stack((np.roll(g,1,axis=0),g),axis=1)
    try:points=np.linalg.solve(L[:,:,:2],-L[:,:,2:])[:,:,0]+offset
    except np.linalg.LinAlgError:return
    if not np.isfinite(points).all():return
    return points
def execute(key,run):
    src=ROOT/'runs'/key
    if not src.is_dir():src=ROOT/'results'/key
    for k,h in get(src/'manifest.json').items():assert sha(src/k)==h
    setting=get(src/'setup.json')
    d=np.load(src/'windows.npz',allow_pickle=False)
    records,images=d['frames'],d['image']
    assert len(records)==len(images)==setting['windows']
    out=ROOT/'runs'/run;out.mkdir(exist_ok=False,parents=True)
    start=time.monotonic()
    rows=[]
    for record,img in zip(records,images):
        x,k,c=map(int,record[:3])
        q=record[5:].reshape(4,2)
        t=time.perf_counter_ns()
        actual=edge(img,record[3:5],q)
        ms=(time.perf_counter_ns()-t)*1.e-6
        row=dict(camera=x,tick=k,code=c,ms=ms,solved=actual is not None)
        if actual is not None:
            row.update(max_px=np.max(np.linalg.norm(actual-q,axis=1)),**{'u'+str(i):z for i,z in enumerate(actual.flat)})
        rows.append(row)
        if len(rows)%300==0:print(len(rows),'windows',round(time.monotonic()-start,1),'s',flush=True)
    table=pd.DataFrame(rows)
    table.to_csv(out/'corners.csv',index=False,float_format='%.14g')
    shutil.copyfile(Path(__file__),out/'edge.py')
    shutil.copyfile(Path(__file__).with_name('TAS-LICENSE'),out/'TAS-LICENSE')
    dump(out/'setup.json',dict(source=key,input_manifest=sha(src/'manifest.json'),layout=setting,
         finished=datetime.now(timezone.utc).isoformat(),cv=cv.__version__,model='TAS direct edge cost with SciPy, on decoded corners. No ROS filtering or smoothing.'))
    dump(out/'manifest.json',{f.name:sha(f) for f in out.iterdir() if f.is_file()})
    print('Sealed',run,sha(out/'manifest.json'),'complete',int(table.solved.sum()),'of',len(rows),'time ms',table.ms.quantile([.5,.95]).tolist())
if __name__=='__main__':
    a,b=sys.argv[1:]
    assert re.fullmatch('MW-[A-Za-z0-9-]+',a) and re.fullmatch('ME-[A-Za-z0-9-]+',b)
    execute(a,b)
