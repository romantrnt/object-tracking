"""Reference for the logarithmic optical width Jacobian. No measured sequence is used here."""
from photo import *
def prediction(pos,H,M,wx,wy):
    A=warp(pos,H)
    f=H[:2,:2]-H[:2,2,None]*H[2,:2]
    sx,sy=np.array([wx,wy])*np.linalg.norm(f,axis=1)
    e=np.linspace(-1.,1.,len(M)+1)
    x=(A[:,0,None]-e)/sx;y=(A[:,1,None]-e)/sy
    fx,fy=[-np.diff(ndtr(q),axis=1) for q in (x,y)]
    return ((fx@M.T)*fy).sum(1)
def check(fn):
    rng=np.random.default_rng(78624)
    worst=np.zeros(10)
    for f in ['4X4_50','APRILTAG_36h11']:
        for k in range(20):
            M=pattern(f,k)
            pts=rng.uniform(-1.45,1.45,(450,2));H=homography(SQ+rng.uniform(-.18,.18,(4,2)),SQ)
            wx,wy=rng.uniform(.04,.16,(2,))
            Z,G=fn(pts,H,M,wx,wy)
            assert np.max(abs(Z-prediction(pts,H,M,wx,wy)))<2.e-12
            for i in range(10):
                u=np.zeros(10);eps=1.5e-6;u[i]=eps
                def offset(a):return prediction(pts,H+np.r_[a[:8],0].reshape(3,3),M,wx*np.exp(a[8]),wy*np.exp(a[9]))
                worst[i]=max(worst[i],np.max(abs(G[:,i]-(offset(u)-offset(-u))/(2*eps))))
    print('18,000 positions, worst across 10 columns',worst)
    assert worst.max()<1.e-6
