"""Square-root 15-error-state navigation. All functions operate on a batch of independent trials.
F and H act on [dp, dv, dtheta_right, dba, dbg]. A state stores L with P = L L^T.
The estimator has no trajectory, true biases, random generator or reference measurements.
"""
from typing import NamedTuple
import numpy as np
from common import G,TAG,TIP,skew,mv,tr,norm

DT=.01
PRIOR=np.repeat([.008,.035,.018,.055,.004],3)
SIGMA_A=.06
SIGMA_G=.006
RW_A=.004
RW_G=.0005
RADIO_SD=.060
E3=np.eye(3)
E15=np.eye(15)
HPOSE=E15[[0,1,2,6,7,8]]

def rot_jac(dw):
    """Rodrigues exponential and right Jacobian. Stable at zero increment."""
    a=norm(dw)[...,None,None]
    x=skew(dw); xx=x@x
    s=np.sinc(a/np.pi)
    b=.5*np.sinc(a/(2*np.pi))**2
    c=np.divide(1-s,a**2,out=1/6-a**2/120+a**4/5040,where=a>1e-3)
    return E3+s*x+b*xx,E3-b*x+c*xx

def log3(r):
    """Principal local rotation vector. Use quaternion extraction near the pi branch."""
    v=(r-tr(r))[...,[2,0,1],[1,2,0]]/2
    s=norm(v); c=(np.trace(r,axis1=-2,axis2=-1)-1)/2
    a=np.arctan2(s,c)
    out=v/np.sinc(a[...,None]/np.pi)
    bad=a>3.13
    if np.any(bad):
        from scipy.spatial.transform import Rotation
        out[bad]=Rotation.from_matrix(r[bad]).as_rotvec()
    return out

def lq(a):
    """Lower square root of A A^T by orthogonal factorization, any factor signs."""
    return tr(np.linalg.qr(tr(a),mode='r'))

class State(NamedTuple):
    p:np.ndarray
    v:np.ndarray
    r:np.ndarray
    ba:np.ndarray
    bg:np.ndarray
    root:np.ndarray

    def plus(self,d):
        dr,j=rot_jac(d[:,6:9])
        updated=self.root.copy()
        updated[:,6:9]=j@updated[:,6:9]
        return State(self.p+d[:,:3],self.v+d[:,3:6],self.r@dr,
                     self.ba+d[:,9:12],self.bg+d[:,12:],updated)

    def tip(self):
        return self.p+self.r@TIP

    def tip_sd(self):
        cols=self.root[:,:3]-(self.r@skew(TIP))@self.root[:,6:9]
        return np.linalg.norm(cols,axis=(1,2))

def initialize(p,v,r):
    zero=np.zeros_like(p)
    return State(p,v,r,zero,zero,np.broadcast_to(np.diag(PRIOR),(len(p),15,15)))

def linearize(r,f,w,h=DT):
    """Discrete transition and map from 12 unit-variance independent noise channels."""
    dr,j=rot_jac(h*w)
    n=len(f)
    F=np.broadcast_to(E15,(n,15,15)).copy()
    F[:,:3,3:6]=h*E3
    F[:,3:6,6:9]=-h*r@skew(f)
    F[:,3:6,9:12]=-h*r
    F[:,:3,6:12]=h/2*F[:,3:6,6:12]
    F[:,6:9,6:9]=tr(dr)
    F[:,6:9,12:]=-h*j
    D=np.zeros((n,15,12))
    D[:,:3,:3]=-.5*h*h*SIGMA_A*r
    D[:,3:6,:3]=-h*SIGMA_A*r
    D[:,6:9,3:6]=-h*SIGMA_G*j
    D[:,9:12,6:9]=np.sqrt(h)*RW_A*E3
    D[:,12:,9:]=np.sqrt(h)*RW_G*E3
    return dr,F,D

def predict(x,force,gyro,h=DT):
    f=force-x.ba
    acc=mv(x.r,f)+G
    dr,F,D=linearize(x.r,f,gyro-x.bg,h)
    L=lq(np.concatenate((F@x.root,D),axis=-1))
    return State(x.p+x.v*h+.5*acc*h*h,x.v+acc*h,x.r@dr,x.ba,x.bg,L)

def update(x,H,residual,sigmas,gate=False,cauchy=False):
    """Joint measurement-state factor. Gate and Cauchy weight apply to scalar ranges only."""
    n,m=residual.shape
    U=H@x.root
    if m==1:
        s0=(U*U).sum(axis=(1,2))+float(sigmas[0])**2
        nis=residual[:,0]**2/s0
        reject=(nis>9)&gate
        sigma=float(sigmas[0])*np.sqrt(1+nis/4) if cauchy else float(sigmas[0])
    else:
        assert not (gate or cauchy)
        reject=np.zeros(n,dtype=bool)
    # LQ gives factors for the innovation and conditional state in one decomposition.
    A=np.zeros((n,15+m,15+m))
    A[:,:m,:m]=(np.diag(sigmas) if np.ndim(sigmas)==1 else np.asarray(sigmas)) if m>1 else 0
    if m==1:A[:,0,0]=sigma
    A[:,:m,m:]=U
    A[:,m:,m:]=x.root
    B=lq(A)
    white=np.linalg.solve(B[:,:m,:m],residual[...,None])[...,0]
    if m>1:nis=np.sum(white**2,axis=1)
    dx=mv(B[:,m:,:m],white)
    dx[reject]=0
    post=np.where(reject[:,None,None],x.root,B[:,m:,m:])
    return x._replace(root=post).plus(dx),nis,reject

def optical(x,p,r,std,deg):
    y=np.column_stack([p-x.p,log3(tr(x.r)@r)])
    sigma=std if np.ndim(std)==2 else np.concatenate([np.broadcast_to(std,(3,)),np.broadcast_to(np.deg2rad(deg),(3,))])
    return update(x,HPOSE,y,sigma)[0]

def range_model(p,r,anchor,lever=TAG):
    offset=p+r@lever-anchor
    distance=norm(offset)
    assert np.all(distance>1e-8)
    unit=offset/distance[:,None]
    J=np.zeros((len(p),1,15))
    J[:,0,:3]=unit
    J[:,0,6:9]=mv(tr(-r@skew(lever)),unit)
    return distance,J

def ranging(x,measured,anchor,sd=RADIO_SD,gate=False,cauchy=False):
    pred,H=range_model(x.p,x.r,anchor)
    return update(x,H,(measured-pred)[:,None],[sd],gate,cauchy)

def nees(x,p,v,r,ba,bg):
    err=np.column_stack([p-x.p,v-x.v,log3(tr(x.r)@r),ba-x.ba,bg-x.bg])
    return norm(np.linalg.solve(x.root,err[...,None])[...,0])**2
