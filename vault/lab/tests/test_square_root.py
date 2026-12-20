"""Independent local checks for the square-root implementation."""
from scipy.spatial.transform import Rotation
import numpy as np
from numpy.testing import assert_allclose as close
from common import NODES,TAG,TIP,tr,skew,mv
from sqrt_filter import rot_jac,log3,initialize,range_model,linearize,predict,update,DT
from synthetic import create,motion

def test_lie():
    rng=np.random.default_rng(417)
    w=rng.normal(size=(64,3))*.3
    w[0]=0
    w[1]*=1e-8
    w[2]=[np.pi-1e-5,0,0]
    r,j=rot_jac(w)
    close(r,Rotation.from_rotvec(w).as_matrix(),atol=1e-14)
    close(log3(r),w,atol=1e-12)
    for s,axis in enumerate(np.eye(3)):
        f=lambda delta:Rotation.from_matrix(tr(r)@Rotation.from_rotvec(w+delta).as_matrix()).as_rotvec()
        close((f(1e-6*axis)-f(-1e-6*axis))/2e-6,j[:,:,s],atol=3e-9)

def test_differentials():
    p,v,r,f,w=motion('chain',421)
    k=184; eps=1e-6
    _,F,D=linearize(r[k:k+1],f[k:k+1],w[k:k+1])
    def one(delta):
        x=initialize(p[k:k+1],v[k:k+1],r[k:k+1]).plus(delta[None])
        y=predict(x,f[k:k+1],w[k:k+1])
        return np.concatenate([y.p[0]-p[k+1],y.v[0]-v[k+1],log3(r[k+1].T@y.r[0]),y.ba[0],y.bg[0]])
    diff=np.stack([(one(a)-one(-a))/(2*eps) for a in np.eye(15)*eps],axis=1)
    close(diff,F[0],atol=1e-9)
    close(one(np.zeros(15)),0,atol=1e-12)
    Q=D[0]@D[0].T
    close(Q[:3,3:6],.06**2*DT**3/2*np.eye(3),atol=1e-20)
    for lever in [TAG,TIP]:
        for anchor in NODES:
            _,J=range_model(p[k:k+1],r[k:k+1],anchor,lever)
            def value(delta):
                rot=r[k]@Rotation.from_rotvec(delta[6:9]).as_matrix()
                return np.linalg.norm(p[k]+delta[:3]+rot@lever-anchor)
            result=np.array([(value(a)-value(-a))/(2*eps) for a in np.eye(15)*eps])
            close(J[0,0],result,atol=2e-9)

def test_joseph():
    rng=np.random.default_rng(83)
    _,z=create('chain',n=4)
    x=initialize(z.p0,z.v0,z.r0)
    x=predict(x,z.imu[0,:,:3],z.imu[0,:,3:])
    P=x.root@tr(x.root)
    for m in (1,6):
        H=rng.normal(size=(m,15)); y=rng.normal(size=(4,m))*.02
        sd=np.full(m,.1)
        updated,nis,_=update(x,H,y,sd)
        R=np.diag(sd**2)
        S=H@P@H.T+R
        K=P@H.T@np.linalg.inv(S)
        dx=mv(K,y)
        close(updated.p,x.p+dx[:,:3],atol=1e-13)
        close(nis,np.sum(y*mv(np.linalg.inv(S),y),axis=1),atol=1e-12)
        A=np.eye(15)-K@H
        B=np.broadcast_to(np.eye(15),(4,15,15)).copy()
        B[:,6:9,6:9]=rot_jac(dx[:,6:9])[1]
        truth=B@(A@P@tr(A)+K@R@tr(K))@tr(B)
        close(updated.root@tr(updated.root),truth,atol=1e-13)
        assert np.linalg.eigvalsh(truth).min()>0

def test_gate_neutral():
    _,z=create('sync',n=9)
    s=initialize(z.p0,z.v0,z.r0)
    post,_,rejected=update(s,np.eye(15)[:1],np.ones((9,1)),[.06],gate=True)
    assert rejected.all()
    for k,f in zip(s,post):close(k,f,atol=1e-14)
