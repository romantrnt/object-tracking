"""Estimate one or two effective log-widths along with pose and tone. No time, label or true scale."""
from compiled import *
from focus_controls import check,prediction
lib=ct.CDLL(str(ROOT/'.runtime/markers/focus.so'))
lib.init_curve.restype=None;lib.init_curve()
direct=lib.adaptive
direct.argtypes=[ct.c_int]*4+[ct.c_void_p]+[ct.c_double]*3+[ct.c_int,F,F,F]
direct.restype=ct.c_int
def adapting(img,q,tag,dims=1,M=None,board=False):
    assert img.dtype==np.uint8 and img.ndim==2 and img.flags.c_contiguous and q.shape==(4,2) and np.isfinite(q).all()
    c=q.mean(0);x,y=map(round,c);u=max(x-36,0);v=max(y-36,0)
    h,w=img.shape;r=min(x+36,w);s=min(y+36,h)
    scale=float(norm(q[[1,2,3,0]]-q).mean()*.5)
    if board:
        u,v=np.maximum(np.floor(q.min(0)-11.).astype(int),0)
        r,s=np.minimum(np.ceil(q.max(0)+12.).astype(int),[w,h])
    if r<=u or s<=v or scale<6:return None,(0,None)
    H=homography((q-c)/scale,SQ)
    if M is None:M=pattern(FAM,tag)
    result=np.empty(13)
    step=direct(dims,r-u,s-v,w,img.ctypes.data+int(v)*w+int(u),c[0]-u,c[1]-v,scale,len(M),M,H,result)
    if step<=0:return None,(step,None)
    answer=warp(SQ,np.linalg.inv(result[:9].reshape(3,3)))*scale+c
    if np.max(norm(answer-q))>2. or not np.isfinite(answer).all():return None,(0,None)
    return answer,(step,result[9:])

def derivative(pts,H,M,x,y):
    mat=lib.derivatives
    mat.argtypes=[ct.c_int,ct.c_int,F,F,F,ct.c_double,ct.c_double,F,F]
    mat.restype=ct.c_int
    z=np.empty(len(pts));J=np.empty((len(pts),10))
    ret=mat(len(pts),len(M),pts,H,M,x,y,z,J)
    assert ret==0
    return z,J
def veto(record):
    n,x=record
    return n<=0 or x[0]<=.35 or x[0]>=2.5 or x[1]<=.35 or x[1]>=2.5 or x[2]>24.
def test():
    check(derivative)
    size=24.
    centre=np.array([41.1,42.7])
    H=np.array([[1.07,.05,-.01],[.04,.962,.05],[.07,-.048,1.]])
    M=pattern(FAM,17)
    q=warp(SQ,np.linalg.inv(H))*size+centre
    v,u=np.indices((90,90))
    points=(np.column_stack([u.ravel(),v.ravel()])-centre)/size
    for dims in [1,2]:
        assert adapting(np.full((90,90),123,dtype=np.uint8),q,17,dims)[0] is None
        for x,y in [(.5,.5),(.8,.8),(1.1,1.1)]+([(.5,1.3),(1.6,.6)] if dims==2 else []):
            img=np.rint(192.-160*prediction(points,H,M,x/size,y/size)).astype('u1').reshape(90,90)
            guess=q+[[.07,-.06],[.06,.03],[-.08,.06],[.04,-.12]]
            assert adapting(255-img,guess,17,dims)[0] is None
            recovered,trace=adapting(img,guess,17,dims)
            assert recovered is not None and not veto(trace)
            diff=max(norm(q-recovered));fitted=trace[1][:2]
            print(dims,x,y,fitted,round(diff,6),trace[0])
            # The two original tangents are at the origin of the renderer's local frame.
            # The estimated widths refer to the mean of the four initial image points.
            m=(guess.mean(0)-centre)/size
            d=H[2,:2]@m+1
            A=norm(H[:2,:2]-H[:2,2,None]*H[2,:2])
            B=norm(H[:2,:2]-warp(m[None],H)[0,:,None]*H[2,:2])
            expected=np.array([x,y])*A*d/B
            print('same tangent',expected,'largest difference',max(abs(fitted-expected)))
            assert diff<.01 and max(abs(fitted-expected))<.006
            # Second construction. Use the same reference pixel in both models.
            c0=guess.mean(0)
            model=homography((q-c0)/size,SQ)
            points2=(np.column_stack([u.ravel(),v.ravel()])-c0)/size
            duplicate=np.rint(192.-160*prediction(points2,model,M,x/size,y/size)).astype('u1').reshape(90,90)
            alt,spec=adapting(duplicate,guess,17,dims)
            assert not veto(spec) and max(norm(alt-q))<.01 and max(abs(spec[1][:2]-[x,y]))<.006
            _,locked=adapting(duplicate,guess,17,0)
            if locked[0]>0:assert (locked[1][:2]==.68).all()
if __name__=='__main__':test()
