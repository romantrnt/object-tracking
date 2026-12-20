"""Generate discrete truth, calibrated sensor draws and nominal priors. No estimator import."""
from dataclasses import dataclass
import numpy as np
from scipy.spatial.transform import Rotation
from common import NODES,G,TAG,TIP,norm,mv,tr,folder,dump
H=.01

@dataclass
class Truth:
    p:np.ndarray
    v:np.ndarray
    r:np.ndarray
    ba:np.ndarray
    bg:np.ndarray

@dataclass
class Sensors:
    p0:np.ndarray
    v0:np.ndarray
    r0:np.ndarray
    imu:np.ndarray
    ir:np.ndarray
    lh:np.ndarray
    range_m:np.ndarray

def motion(family,steps,rate=1.,offset=0.):
    """Trajectory defined on the discrete previous-orientation translation grid."""
    t=H*np.arange(steps+3)*rate+offset
    if family=='sync':
        p0=[4.4,4.,1.5]; v0=[1.,0.,.48]
        a=[-1.4*np.sin(1.4*t),.85*np.cos(1.8*t),-1.2*np.sin(2.5*t)]
        euler=[.52*np.sin(2*t),.25*np.cos(3*t),.86*np.sin(3.2*t)]
    elif family=='chain':
        p0=[4.8,4.9,1.5]; v0=[1.2,0.,.376]
        a=[-2.4*np.sin(2*t),.7*np.cos(1.8*t),-.94*np.sin(2.5*t)]
        euler=[.33*np.sin(3*t),.104*np.cos(4.2*t),.54*np.sin(2*t)]
    else:raise ValueError(family)
    a=np.column_stack(a)*rate**2
    r=Rotation.from_euler('ZXY',np.column_stack(euler)).as_matrix()
    gyro=Rotation.from_matrix(tr(r[:-1])@r[1:]).as_rotvec()/H
    force=mv(tr(r),a-G)
    v=np.zeros_like(a)
    v[0]=np.array(v0)*rate
    v[1:]=v[0]+np.cumsum(a[:-1]*H,axis=0)
    p=np.zeros_like(a)
    p[0]=p0
    p[1:]=p0+np.cumsum((v[:-1]+v[1:])*H/2,axis=0)
    return p,v,r,force,gyro

def create(family,n=32,root=None,rate=1.,export=False):
    chain=family=='chain'
    if root is None:root=6319 if chain else 271828
    T,F=(421,33) if chain else (385,27)
    p,v,r,f,w=motion(family,T,rate)
    rng=np.random.SeedSequence(root).spawn(n)
    noise=np.stack([np.random.default_rng(seed).standard_normal((T,F)) for seed in rng],axis=1)
    err=noise[0,:,:15]*np.repeat([.008,.035,.018,.055,.004],3)
    ba=err[:,9:12]+np.cumsum(noise[:,:,6:9]*(np.arange(T)>0)[:,None,None],axis=0)*.004*np.sqrt(H)
    bg=err[:,12:15]+np.cumsum(noise[:,:,9:12]*(np.arange(T)>0)[:,None,None],axis=0)*.0005*np.sqrt(H)
    imu=np.concatenate([f[:T-1,None]+ba[:-1]+.06*noise[1:,:,:3],w[:T-1,None]+bg[:-1]+.006*noise[1:,:,3:6]],axis=2)
    def pose(col,sd,deg):
        meas=p[:T,None]+sd*noise[:,:,col:col+3]
        q=Rotation.from_rotvec(noise[:,:,col+3:col+6].reshape(-1,3)*np.deg2rad(deg)).as_matrix().reshape(T,n,3,3)
        qr=Rotation.from_matrix((r[:T,None]@q).reshape(-1,3,3)).as_quat().reshape(T,n,4)
        return np.concatenate([meas,qr],axis=2)
    z=Sensors(p[0]-err[:,:3],v[0]-err[:,3:6],r[0]@Rotation.from_rotvec(-err[:,6:9]).as_matrix(),
        imu,pose(12,.004,.18),pose(18,.007,.30) if chain else np.empty((0,n,7)),
        norm((p[:T]+r[:T]@TAG)[:,None]-NODES)[:,None]+.06*noise[:,:,-9:])
    truth=Truth(p,v,r,ba,bg)
    if export:
        out=folder('raw')
        # Only write actual device epochs in the public packet file. Unmasked captures support paired scenarios.
        compact={'p0':z.p0,'v0':z.v0,'r0':z.r0,'imu':z.imu,'imu_end_ms':np.arange(1,T)*10}
        for name,k in [('ir',2),('lh',4),('range_m',10)]:
            values=getattr(z,name)
            if not len(values):continue
            compact[name]=values[k::k]
            compact[name+'_capture_ms']=np.arange(k,T,k)*10
        np.savez_compressed(out/(family+'_sensors.npz'),**compact)
        np.savez_compressed(out/(family+'_truth.npz'),**vars(truth))
        dump(out/(family+'_schema.json'),dict(source='synthetic, before masks and bias interventions',root=root,draws=n,
            rng='NumPy default_rng for each SeedSequence.spawn child',draw_shape=[T,F],duration_ms=(T-1)*10,
            layout='time first and draw second on noisy streams, draw first on priors. Nominal truth shared. Time in ms.',
            truth='p[m], v[m/s], r[body to world matrix] start at t=0 and extend 30 ms for forecast. ba[m/s²], bg[rad/s] start at t=0 and stop at final sample.',
            imu='Fx Fy Fz [m/s²] and wx wy wz [rad/s] averaged as piecewise-constant inputs over previous 10 ms interval',
            ir='x y z [m] followed by qx qy qz qw. std 0.004 m and 0.18 deg',
            lh='x y z [m] followed by qx qy qz qw. std 0.007 m and 0.30 deg. chain only',
            range_m='9 simultaneous ranges from N1 to N9. std 0.06 m. Before +0.45 m interference on N1 and N5 in relevant modes.',
            anchors_m=NODES,gravity_mps2=G,tip_m=TIP,tag_m=TAG,
            initial_std=[.008,.035,.018,.055,.004],imu_sample_std=[.060,.006],bias_rw=[.004,.0005]))
    return truth,z
