"""Fit a coded square in a noisy image patch. No motion, sequence, world pose, or scoring labels are inputs.

Interpolate the dictionary's cells analytically by integrating a Gaussian kernel in module coordinates.
This model ignores shear of the point-spread function, motion smear and textured backgrounds.
A detector provides the initial correspondence and identity. The refinement cannot create an ID.
"""
from pathlib import Path
from functools import lru_cache
import json,time,sys,re,shutil
from datetime import datetime,timezone
import numpy as np
import pandas as pd
import cv2 as cv
from scipy.special import ndtr
from common import ROOT,sha,dump,get
cv.setNumThreads(1)
SQ=np.array([[-1.,-1.],[1,-1],[1,1],[-1,1]])
@lru_cache(maxsize=24)
def pattern(family,code):
    dictionary=cv.aruco.getPredefinedDictionary(getattr(cv.aruco,'DICT_'+family))
    return 1.-cv.aruco.generateImageMarker(dictionary,code,dictionary.markerSize+2)/255.
def homography(a,b):
    return cv.getPerspectiveTransform(a.astype(np.float32),b.astype(np.float32))
def warp(a,H):
    w=a@H[:2,:2].T+H[:2,2]
    return w/(a@H[2,:2]+H[2,2])[:,None]
def design(pos,H,M,sigma,derivative=True):
    """First-order inverse warp. Normalize by half the apparent edge length to condition the fit."""
    A=warp(pos,H)
    q=pos@H[2,:2]+1
    center=H[:2,2]
    shift=H[:2,:2]-center[:,None]*H[2,:2]
    width=sigma*np.linalg.norm(shift,axis=1)
    n=len(M);edges=np.linspace(-1,1,n+1)
    x=(A[:,0,None]-edges)/width[0]
    y=(A[:,1,None]-edges)/width[1]
    Fx=-np.diff(ndtr(x),axis=1)
    Fy=-np.diff(ndtr(y),axis=1)
    left=Fx@M.T;right=Fy@M
    weight=np.sum(left*Fy,axis=1)
    if not derivative:return weight
    B=np.c_[pos,np.ones(len(pos))]/q[:,None]
    grad=[]
    for z,w,T in ((x,width[0],right),(y,width[1],left)):
        diff=-np.diff(np.exp(-.5*z*z),axis=1)/(np.sqrt(2*np.pi)*w)
        grad.append(np.sum(diff*T,axis=1))
    u,v=grad
    J=np.c_[B*u[:,None],B*v[:,None],-B[:,:2]*(u*A[:,0]+v*A[:,1])[:,None]]
    return weight,J
def refine(image,left_top,corners,M,sigma=.68,steps=7,design=design):
    centre=corners.mean(axis=0)
    scale=np.mean(np.linalg.norm(np.roll(corners,-1,axis=0)-corners,axis=1))*.5
    if scale<6:return None
    p=(corners-centre)/scale
    H=homography(p,SQ)
    v,u=np.indices(image.shape)
    points=(np.column_stack((u.ravel(),v.ravel()))+left_top-centre)/scale
    # Use a narrow rim inside the quiet zone. Other tags are not masked by the simulator.
    select=np.max(abs(warp(points,H)),axis=1)<=1+min(.27,2.75/scale)
    points=points[select]
    gray=image.ravel()[select].astype(float)
    best=np.inf;accepted=None
    if len(points)<100:return None
    for i in range(steps+1):
        z,J=design(points,H,M,sigma/scale)
        # Fit unknown illumination and contrast on the patch.
        B=np.c_[np.ones(len(z)),z]
        a,b=np.linalg.lstsq(B,gray,rcond=1.e-10)[0]
        if b>=-30:return None
        residual=gray-a-b*z
        loss=np.mean(np.sqrt(1+(residual/12.)**2)-1)
        if loss>=best:break
        best=loss
        refined=warp(SQ,np.linalg.inv(H))*scale+centre
        accepted=(refined,np.sqrt(np.mean(residual**2)),i)
        if i>=steps:break
        weights=(1+(residual/12.)**2)**(-.25)
        D=np.column_stack((J*b,B))
        inc,_,rank,_=np.linalg.lstsq(D*weights[:,None],weights*residual,rcond=1.e-10)
        if rank<10 or np.linalg.norm(inc[:8])*scale<1e-3:break
        H=H+np.r_[inc[:8],0].reshape(3,3)
    if accepted is not None and np.max(np.linalg.norm(accepted[0]-corners,axis=1))>2.:return None
    return accepted
def check():
    rng=np.random.default_rng(821)
    M=pattern('APRILTAG_36h11',17)
    assert len(M)==8 and np.array_equal(M[0],np.ones(8))
    # Test the analytic inverse-warp Jacobian with fixed module widths.
    H=np.eye(3)
    P=rng.uniform(-1.2,1.2,size=(120,2));eps=1e-6
    z,J=design(P,H,M,.07)
    # For translations and projective terms the kernel width is stationary at this origin.
    err=[]
    for i in [1,2,3,5,6,7]:
        d=np.zeros_like(H);d.flat[i]=eps
        err.append(max(abs((design(P,H+d,M,.07,False)-design(P,H-d,M,.07,False))/(2*eps)-J[:,i])))
    assert max(err)<5e-6,err
    # A uniform image cannot validate a marker.
    assert refine(np.full((40,40),128),[0,0],SQ*10+20,M) is None
    print('Gradient max error',max(err),'blank rejected')
    return max(err)
def execute(key,run):
    test=check()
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
        M=pattern(setting['family'],c)
        q=record[5:].reshape(4,2)
        t=time.perf_counter_ns()
        result=refine(img,record[3:5],q,M)
        ms=(time.perf_counter_ns()-t)*1.e-6
        row=dict(camera=x,tick=k,code=c,ms=ms,solved=result is not None)
        if result is not None:
            actual,rms,steps=result
            row.update(rms_gray=rms,steps=steps,max_px=np.max(np.linalg.norm(actual-q,axis=1)),
                      **{'u'+str(i):z for i,z in enumerate(actual.flat)})
        rows.append(row)
        if len(rows)%300==0:print(len(rows),'windows',round(time.monotonic()-start,1),'s',flush=True)
    table=pd.DataFrame(rows)
    table.to_csv(out/'corners.csv',index=False,float_format='%.14g')
    shutil.copyfile(Path(__file__),out/'photo.py')
    dump(out/'setup.json',dict(source=key,input_manifest=sha(src/'manifest.json'),layout=setting,gradient_check=test,
         finished=datetime.now(timezone.utc).isoformat(),cv=cv.__version__,model='black occupancy, 0.68 px isotropic Gaussian, up to seven relinearizations, robust scale 12 gray levels, reject movement > 2 px, no temporal prior'))
    dump(out/'manifest.json',{f.name:sha(f) for f in out.iterdir() if f.is_file()})
    print('Sealed',run,sha(out/'manifest.json'),'complete',int(table.solved.sum()),'of',len(rows),'time ms',table.ms.quantile([.5,.95]).tolist())
if __name__=='__main__':
    if len(sys.argv)==1:check()
    else:
        a,b=sys.argv[1:]
        assert re.fullmatch('MW-[A-Za-z0-9-]+',a) and re.fullmatch('MP-[A-Za-z0-9-]+',b)
        execute(a,b)
