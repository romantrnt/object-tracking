"""A complete photometric fit in C, with the original SVD fallback and an independent comparison."""
from compiled import *
import cv2 as cv
cv.setNumThreads(1)
lib=ct.CDLL(str(ROOT/'.runtime/markers/quick.so'))
lib.init_curve.restype=None;lib.init_curve()
direct=lib.pattern8
direct.argtypes=[ct.c_int]*3+[ct.c_void_p]+[ct.c_double]*3+[ct.c_int,F,F,F]
direct.restype=ct.c_int
def rapid(img,q,tag):
    assert img.dtype==np.uint8 and img.ndim==2 and img.flags.c_contiguous and q.shape==(4,2) and np.isfinite(q).all()
    c=q.mean(0);x,y=map(round,c);u=max(x-36,0);v=max(y-36,0)
    h,w=img.shape;r=min(x+36,w);s=min(y+36,h)
    scale=float(norm(q[[1,2,3,0]]-q).mean()*.5)
    if r<=u or s<=v or scale<6:return None,0
    H=homography((q-c)/scale,SQ)
    M=pattern(FAM,tag)
    result=np.empty_like(H)
    step=direct(r-u,s-v,w,img.ctypes.data+v*w+u,c[0]-u,c[1]-v,scale,len(M),M,H,result)
    if step<0:return update(img,q,tag),-1
    if not step:return None,0
    answer=warp(SQ,np.linalg.inv(result))*scale+c
    if np.max(norm(answer-q))>2. or not np.isfinite(answer).all():return None,0
    return answer,step
def compare():
    g={d:truth(d,shift=phase) for d in IDS}
    d=April(1)
    pilot=np.full((128,128),177,dtype='u1')
    assert rapid(pilot,SQ*15+58,17)[0] is None
    assert rapid(pilot,SQ*4+58,17)[0] is None
    for name in ['room','plain','soft','drag','jpeg']:
        shifts=[];mismatch=0;timepairs=[];fallback=0
        for k in [2,38,278,330,650]:
            for c in [4,6]:
                img=render(g,c,k,cases[name])
                for tag,p,*_ in selective(img,d)[0]:
                    if tag not in TAG.values():continue
                    q=correspondence('april-full',p)
                    t=time.perf_counter_ns()
                    a=update(img,q,tag)
                    u=time.perf_counter_ns()
                    b,code=rapid(img,q,tag)
                    v=time.perf_counter_ns()
                    timepairs.append([(u-t)*1.e-6,(v-u)*1.e-6])
                    fallback+=int(code<0)
                    mismatch+=int((a is None)!=(b is None))
                    if a is not None and b is not None:shifts.append(max(norm(b-a)))
        print(name,len(timepairs),fallback,'fallback',mismatch,'mismatch','max px',max(shifts),'median ms',np.median(timepairs,0))
        assert mismatch==0 and max(shifts)<1.e-6
    d.close()
if __name__=='__main__':compare()
