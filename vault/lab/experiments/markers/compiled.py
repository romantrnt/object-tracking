"""Independent C implementation of the same module integral. Verify numerics before benchmarking."""
from common import ROOT,norm
from photo import design,pattern,refine,homography,warp,SQ
from independent import IDS,TAG,FAM,cases,truth,phase,correspondence,render
from contrast import selective,April
from pathlib import Path
from scipy.special import ndtr
import numpy as np,ctypes as ct,time
F=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
library=ct.CDLL(str(ROOT/'.runtime/markers/blur.so'))
library.init_curve.restype=None;library.init_curve()
kernel=library.blur
kernel.argtypes=[ct.c_int,ct.c_int,F,F,F,ct.c_double,F,F]
kernel.restype=ct.c_int
def model(pos,H,M,sigma,derivative=True):
    k=len(pos)
    assert pos.shape==(k,2) and H.shape==(3,3) and M.shape==(len(M),len(M))
    z=np.empty(k);J=np.empty((k,8))
    code=kernel(k,len(M),*(np.ascontiguousarray(p,dtype=np.float64) for p in (pos,H,M)),float(sigma),z,J)
    assert code==0,code
    return (z,J) if derivative else z
def update(img,q,tag,accelerated=True):
    center=np.rint(q.mean(0)).astype(int)
    lo=np.maximum(center-36,0);hi=np.minimum(center+36,img.shape[::-1])
    small=img[lo[1]:hi[1],lo[0]:hi[0]]
    ans=refine(small,lo,q,pattern(FAM,tag),design=model if accelerated else design)
    return ans[0] if ans is not None else None
def check():
    rng=np.random.default_rng(68041)
    m=[0.,0.]
    for f in ['4X4_50',FAM]:
        for k in range(50):
            tag=pattern(f,k)
            pts=rng.uniform(-1.4,1.4,(1000,2))
            H=homography(SQ+rng.uniform(-.06,.06,(4,2)),SQ)
            width=.68/rng.uniform(6.,30.)
            for i,(a,b) in enumerate(zip(design(pts,H,tag,width),model(pts,H,tag,width))):
                m[i]=max(m[i],abs(a-b).max())
    print('100,000 integrals. Max error in fraction and derivative',*m)
    assert max(m)<1.e-9
    t=0;d=0.;g={a:truth(a,shift=phase) for a in IDS}
    detector=April(1);stats=[[],[]]
    for case in ['room','plain','soft','drag']:
        for k in [2,38,278,330,650]:
            for c in [4,6]:
                img=render(g,c,k,cases[case])
                for tag,p,*_ in selective(img,detector)[0]:
                    if tag not in TAG.values():continue
                    q=correspondence('april-full',p)
                    out=[]
                    for i in ((1,0) if t%2 else (0,1)):
                        h=time.perf_counter_ns()
                        out.append(update(img,q,tag,accelerated=bool(i)))
                        stats[i].append((time.perf_counter_ns()-h)*1.e-6)
                    t+=1
                    a,b=out
                    assert (a is None)==(b is None)
                    if a is not None:d=max(d,max(norm(a-b)))
    print(t,'fits, max px difference',d,'P50/P95 ms',np.percentile(stats,[50,95],axis=1))
    assert d<1.e-7
    detector.close()
if __name__=='__main__':check()
