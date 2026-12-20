"""Does a relative rotation still help when both the block and hand lose optical tracking?
A 21-state Joseph filter carries a block attitude and its gyro bias in addition to the hand.
The only remaining world measurements during the gap are the same nine hand-tag ranges.
"""
from dataclasses import dataclass
from typing import NamedTuple
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation as Rot
from common import folder,RUN,tr,mv,hit,norm,NODES,TIP,dump
from block import K,N,START,END,frames,compose,CASES,NOISE,PREFIX,DEG
from synthetic import create
from navigation import packets,standard
import sqrt_filter as sf

T0=START-1
I=np.eye(21)
E=np.eye(3)

class Joint(NamedTuple):
    p:np.ndarray
    v:np.ndarray
    r:np.ndarray
    ba:np.ndarray
    bg:np.ndarray
    b:np.ndarray
    bias:np.ndarray
    P:np.ndarray

def advance(x,imu,gyro):
    force=imu[:,:3]-x.ba
    step,F,D=sf.linearize(x.r,force,imu[:,3:]-x.bg)
    a=mv(x.r,force)+[0,0,-9.80665]
    db,j=sf.rot_jac((gyro-x.bias)*.01)
    U=np.broadcast_to(I,(N,21,21)).copy()
    U[:,:15,:15]=F
    U[:,15:18,15:18]=tr(db)
    U[:,15:18,18:]=-.01*j
    Q=np.zeros_like(x.P)
    Q[:,:15,:15]=D@tr(D)
    Q[:,15:18,15:18]=(.006*.01)**2*j@tr(j)
    Q[:,18:,18:]=.01*.0005**2*E
    return Joint(x.p+.01*x.v+.00005*a,x.v+.01*a,x.r@step,x.ba,x.bg,
                 x.b@db,x.bias,U@x.P@tr(U)+Q)

def correct(x,H,res,V):
    C=x.P@tr(H)
    S=H@C+V
    gain=tr(np.linalg.solve(S,tr(C)))
    delta=mv(gain,res)
    A=I-gain@H
    posterior=A@x.P@tr(A)+gain@V@tr(gain)
    d1,j1=sf.rot_jac(delta[:,6:9])
    d2,j2=sf.rot_jac(delta[:,15:18])
    reset=np.broadcast_to(I,x.P.shape).copy()
    reset[:,6:9,6:9]=j1
    reset[:,15:18,15:18]=j2
    return Joint(x.p+delta[:,:3],x.v+delta[:,3:6],x.r@d1,x.ba+delta[:,9:12],
                 x.bg+delta[:,12:15],x.b@d2,x.bias+delta[:,18:],reset@posterior@tr(reset))

def reference(z):
    # At deadline 150 the final pre-gap capture t=148 has arrived on both channels.
    observed={}
    for receipt,t,_,k,obs in packets(z,standard('chain','ranges')):
        if t>=START:continue
        assert receipt<=START and k in 'il'
        observed.setdefault(t,[]).append((k,obs))
    x=sf.initialize(z.p0,z.v0,z.r0)
    for t in range(1,START):
        x=sf.predict(x,z.imu[t-1,:,:3],z.imu[t-1,:,3:])
        for _,o in sorted(observed.get(t,[])):x=sf.optical(x,*o)
    return x

@dataclass(frozen=True)
class Mode:
    label:str
    choice:str
    angle:float=.10
    bias:float=.05
    slip:float=0.

MODES=[Mode('no_link','off'),Mode('known_pose','reacquired'),
       Mode('coast','local'),Mode('loose','local',.50,.25),
       Mode('poor','local',1.,.50),Mode('optimistic','over',.50,.25),
       Mode('remount','local',.10,.05,.50),Mode('coast_no_rf','local_norf'),
       Mode('alone_no_rf','off_norf')]

def replay21(mode,q,z,source,obs,draws,initial):
    t=T0
    old=initial
    sigma=DEG*np.repeat([mode.angle,mode.bias],3)
    bprior=source[t]@sf.rot_jac(-sigma[:3]*draws[t,:,:3])[0]
    # same bias drift and sample noise as on the object, independent samples
    bias=sigma[3:]*draws[t,:,3:6]+np.cumsum(draws[START:END,:,3:6]*.00005,axis=0)
    bias=np.concatenate([(sigma[3:]*draws[t,:,3:6])[None],bias])
    rates=Rot.from_matrix(tr(source[t:END-1])@source[t+1:END]).as_rotvec()/.01
    sampled=rates[:,None]+bias[:-1]+draws[START:END,:,:3]*.006
    P=np.zeros((N,21,21))
    P[:,:15,:15]=old.root@tr(old.root)
    assumed=sigma if mode.choice!='over' else DEG*np.repeat([.01,.005],3)
    P[:,15:,15:]=np.diag(assumed**2)
    states={t:Joint(*old[:5],bprior,np.zeros_like(old.bg),P)}
    use_b=not mode.choice.startswith('off')
    aid=obs['local_r']@Rot.from_euler('z',mode.slip,degrees=True).as_matrix()
    tests=[];values=[];traces=[]
    cache={}
    for now in range(START,END):
        first=now
        if now-2 in K and use_b:
            cache.setdefault(now-2,[]).append('w')
            first=now-2
        if now-5>=START and (now-5)%10==0 and not mode.choice.endswith('norf'):
            cache.setdefault(now-5,[]).append('u')
            first=now-5
        x=states[first-1]
        for t in range(first,now+1):
            x=advance(x,z.imu[t-1],sampled[t-START])
            for kind in sorted(cache.get(t,[])):
                if kind=='u':
                    for j,anchor in enumerate(NODES):
                        pred,h=sf.range_model(x.p,x.r,anchor)
                        H=np.zeros((N,1,21))
                        H[:,:,:15]=h
                        x=correct(x,H,(z.range_m[t,:,j]-pred)[:,None],np.eye(1)*.06**2)
                else:
                    j=(t-START)//4
                    H=np.zeros((N,3,21))
                    H[:,:,6:9]=E
                    if mode.choice=='reacquired':
                        y=sf.log3(tr(x.r)@obs['observed_r'][j])
                        V=obs['R'][j,:,3:,3:]
                    else:
                        a=tr(x.b)@x.r
                        H[:,:,15:18]=-tr(a)
                        y=sf.log3(tr(a)@aid[j])
                        V=E*(.5*DEG)**2
                    x=correct(x,H,y,V)
            states[t]=x
        v=q.r[now,:,1]
        w=x.r[...,1]
        phi=np.arctan2(norm(np.cross(v,w)),w@v)/DEG
        true=q.p[now]+q.r[now]@TIP
        pos=x.p+x.r@TIP
        wall=1000*norm(hit(pos,w)-hit(true,v))
        assert np.isfinite(wall).all()
        bd=norm(x.bg-q.bg[now])/DEG
        ang=norm(sf.log3(tr(x.r)@q.r[now]))/DEG
        rb=norm(sf.log3(tr(x.b)@source[now]))/DEG
        values.append(np.stack([phi,wall,1000*norm(pos-true),bd,ang,rb],axis=-1))
        if now in (150,199,249,299,349):
            eig=np.linalg.eigvalsh(x.P)
            assert eig.min()>0 and abs(x.P-tr(x.P)).max()<1e-12
            tests.append([now,eig.min(),eig.max(),abs(x.P-tr(x.P)).max()])
        traces.append(np.r_[x.r[0].ravel(),x.b[0].ravel(),x.bg[0],x.bias[0]])
    a=np.stack(values)
    eh=np.column_stack([q.p[now]-x.p,q.v[now]-x.v,sf.log3(tr(x.r)@q.r[now]),q.ba[now]-x.ba,q.bg[now]-x.bg])
    loss=np.sum(eh*np.linalg.solve(x.P[:,:15,:15],eh[...,None])[...,0],axis=1)
    return a,loss,np.array(tests),np.stack(traces),sampled,bias

def finite(q,r):
    # Kinematic information in relative rotation alone. Constant unknown local gyro biases.
    # A constant relative rotation leaves a three-dimensional bias gauge.
    rows=[]
    for kind,a in [('still',np.broadcast_to(np.eye(3),(len(K),3,3))),
                    ('single',Rot.from_euler('z',np.linspace(0.,1.3,len(K))[:,None]).as_matrix()),
                    ('trajectory',tr(r[K])@q.r[K])]:
        # omega_H - R_BH^T omega_B from the derivative of a continuously known relative rotation
        H=np.concatenate((np.broadcast_to(E,a.shape),-tr(a)),axis=-1).reshape(-1,6)
        s=np.linalg.svd(H,compute_uv=False)
        rows.append(dict(motion=kind,rank=int(np.linalg.matrix_rank(H)),sigma=s))
    assert [x['rank'] for x in rows]==[3,5,6]
    return rows

def run():
    out=folder('block')
    q,z=create('chain',N,PREFIX)
    spec=next(c for c in CASES if c.key=='registered_pose')
    frame=frames(q);source=frame[1]
    noise=np.random.default_rng(NOISE).normal(size=(len(K),N,12))
    _,obs=compose(spec,q,frame,noise)
    draws=np.random.default_rng(192747).normal(size=(END,N,6))
    ini=reference(z)
    info=finite(q,source)
    print(info,flush=True)
    tables=[];archive={};checks=[]
    ref=np.load(out/'errors.npz')
    metrics=['direction_deg','wall_mm','tip_mm','bias_dps','angle_deg','block_angle_deg']
    for mode in MODES:
        k=mode.label
        a,nis,tests,tr,im,bias=replay21(mode,q,z,source,obs,draws,ini)
        if k in ('no_link','known_pose'):
            name='room' if k=='no_link' else 'registered_axis'
            for j,m in enumerate(metrics[:-1]):
                de=float(np.max(abs(a[...,j]-ref[name+'_'+m])))
                checks.append(dict(case=k,metric=m,delta=de))
                assert de<1e-6,checks[-1]
        r={('end_' if j in (3,5) else 'peak_')+m:(a[-1,:,j] if j in (3,5) else a[...,j].max(axis=0)) for j,m in enumerate(metrics)}
        f=pd.DataFrame(dict(case=k,draw=np.arange(N),nees=nis,**r))
        tables.append(f)
        archive[k]=a
        archive[k+'_stability']=tests
        archive[k+'_sample']=tr
        if k in ('coast','loose','poor'):
            archive[k+'_gyro']=im
            archive[k+'_bias']=bias
        print(k,f.drop(columns=['case','draw']).median().round(5).values,'mean NEES',round(nis.mean(),2),flush=True)
    trials=pd.concat(tables,ignore_index=True)
    trials.to_csv(out/'coast-trials.csv',index=False)
    trials.groupby('case',sort=False).median().drop(columns='draw').to_csv(out/'coast-medians.csv')
    np.savez_compressed(out/'coast.npz',**archive,unit_draws=draws)
    rng=np.random.default_rng(192748)
    ix=rng.integers(0,N,size=(20000,N))
    deltas=[]
    for f in tables:
        k=f.case.iloc[0]
        base=tables[-1] if k.endswith('no_rf') else tables[0]
        for m in r:
            d=(f[m]-base[m]).values
            ci=np.percentile(np.median(d[ix],axis=1),[2.5,97.5])
            if m=='end_block_angle_deg':continue
            deltas.append(dict(case=k,metric=m,control=base.case.iloc[0],delta=np.median(d),lo=ci[0],hi=ci[1],wins=sum(d<0)))
    pd.DataFrame(deltas).to_csv(out/'coast-contrasts.csv',index=False)
    dump(out/'coast-design.json',dict(checks=checks,prior_slot_ms=1490,gyro_seed=192747,bootstrap_seed=192748,
        models=[vars(x) for x in MODES],relative_kinematics=info,metrics=metrics,
        definition='21-state causal replay at 100 Hz. The last pre-gap hand update is available at the first deadline. Independent block rotation and bias priors at 1490 ms. Relative 25 Hz orientation with 20 ms receipt lag, 0.5 deg per axis. No local position update. Overconfident assumes 0.01 deg and 0.005 deg/s instead of 0.5 and 0.25. 15-state marginal NEES at 3490 ms.',
        scope='Even without radio a hand and a block both have inherited room priors here. Without those priors a pure relative link has no room gauge. The six-column rank concerns ideal relative-rate residuals and constant biases only.',
        archive='Per scenario arrays contain 200 x 64 x 6 in the named order. First state stores 9+9 entries of the hand and block rotations then angular biases. Stability columns are time tick, min eigenvalue, max eigenvalue and max skew.'))
if __name__=='__main__':run()
