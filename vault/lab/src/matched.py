"""Match the number, timestamps and marginal precision of pose observations before changing dependencies."""
from common import RUN,folder,dump,norm,tr,TIP,hit
from synthetic import create
from navigation import bootstrap
import numpy as np
import pandas as pd
import sqrt_filter as sf
N=64
SEED=29643
NOISE=29644
STD=np.repeat([.004,np.deg2rad(.18)],3)
CASES=['one25','one50','pair25','relabeled','rho_naive','rho_joint','common_bias','same_loss','staggered','blind']
def schedule(name):
    rows=[]
    for tick in range(1,421):
        within=150<=tick<350
        channels=[]
        if not within:
            if tick%2==0:channels=[0]
        elif name=='one50' and tick%2==0:
            channels=[int((tick-150)%4==2)]
        elif (tick-150)%4==0 and name!='blind':
            if name=='one25':channels=[0]
            elif name=='same_loss':channels=[0,1] if tick>=250 else []
            elif name=='staggered':channels=[1 if tick<250 else 0]
            else:channels=[0,1]
        rows.append(channels)
    return rows
def run_case(key,q,z,A,B):
    x=sf.initialize(z.p0,z.v0,z.r0)
    rho=.90 if key in ['rho_naive','rho_joint'] else 0.
    model=rho if key=='rho_joint' else 0.
    C=np.kron(np.array([[1.,model],[model,1.]]),np.diag(STD**2))
    chol=np.linalg.cholesky(C)
    rows=schedule(key)
    all_state=[];timing=[];nises=[]
    observed=[];last=-1000;count=0
    for t,ids in enumerate(rows,1):
        x=sf.predict(x,z.imu[t-1,:,:3],z.imu[t-1,:,3:])
        if ids:
            last=t
            residual=[]
            for j in ids:
                i=t-2 if key=='one50' and j==1 else t
                e=A[i] if j==0 else rho*A[i]+np.sqrt(1-rho*rho)*B[i]
                p=q.p[t]+e[:,:3]*STD[:3]
                if key=='common_bias' and 150<=t<350:p=p+[.03,0,0]
                r=q.r[t]@sf.rot_jac(e[:,3:]*STD[3:])[0]
                residual.append(np.c_[p-x.p,sf.log3(tr(x.r)@r)])
                observed.append([t,j,i])
            k=len(ids)
            H=np.tile(sf.HPOSE,(k,1))
            x,nis,_=sf.update(x,H,np.concatenate(residual,axis=1),chol if k==2 else STD)
            if 150<=t<350:
                nises.append(nis/(6*k));count+=k
        if 150<=t<350:
            timing.append([t*10,len(ids),(t-last)*10])
            all_state.append(x)
    p,v,r,ba,bg,root=[np.stack([x[i] for x in all_state]) for i in range(6)]
    ticks=np.arange(150,350)
    P=p+r@TIP
    true=q.p[ticks]+q.r[ticks]@TIP
    tip=norm(P-true[:,None])*1000
    center=norm(p-q.p[ticks,None])*1000
    angle=np.rad2deg(norm(sf.log3(tr(r)@q.r[ticks,None])))
    wall=1000*norm(hit(P,r[...,1])-hit(true,q.r[ticks,...,1])[:,None])
    assert np.isfinite(wall).all()
    age=np.array(timing)[:,2]
    valid=age<=80
    nees=sf.nees(all_state[-1],q.p[349],q.v[349],q.r[349],q.ba[349],q.bg[349])
    frame=pd.DataFrame(dict(case=key,draw=np.arange(len(z.p0)),messages=count,age_held_ms=int((~valid).sum()*10),
         tip_peak_mm=tip.max(0),center_peak_mm=center.max(0),wall_peak_mm=wall.max(0),angle_peak_deg=angle.max(0),
         tip_pass=(tip.max(0)<=20),mean_nis_per_dof=np.mean(nises,axis=0) if nises else np.nan,end_nees=nees))
    return frame,dict(tip=tip,center=center,angle=angle,wall=wall,timing=np.asarray(timing),inputs=np.asarray(observed))
def run():
    out=folder('diversity')
    q,z=create('chain',n=N,root=SEED)
    A,B=np.random.default_rng(NOISE).normal(size=(2,421,N,6))
    np.savez_compressed(out/'pose-input.npz',A=A,B=B,imu=z.imu,p0=z.p0,v0=z.v0,r0=z.r0,truth_p=q.p,truth_r=q.r,
        truth_v=q.v,truth_ba=q.ba,truth_bg=q.bg,sigma=STD)
    tables=[];rec={};result={}
    for name in CASES:
        f,t=run_case(name,q,z,A,B)
        tables.append(f);result[name]=f.tip_peak_mm.values
        for k,v in t.items():rec[name+'_'+k]=v
    for k in ['tip','center','angle','wall','timing','inputs']:
        np.testing.assert_array_equal(rec['pair25_'+k],rec['relabeled_'+k])
    np.savez_compressed(out/'pose-series.npz',**rec)
    full=pd.concat(tables)
    full.to_csv(out/'pose-trials.csv',index=False)
    summary=full.groupby('case',sort=False).agg(messages=('messages','first'),held_ms=('age_held_ms','first'),tip_mm=('tip_peak_mm','median'),
      pass_20=('tip_pass','sum'),centre_mm=('center_peak_mm','median'),angle_deg=('angle_peak_deg','median'),
      wall_mm=('wall_peak_mm','median'),mean_nees=('end_nees','mean'),nis_per_dof=('mean_nis_per_dof','mean'))
    assert list(summary.messages)==[50,100,100,100,100,100,100,50,50,0]
    print(summary.round(4).to_string())
    summary.to_csv(out/'pose-summary.csv')
    controls=[('pair25','one50'),('pair25','one25'),('relabeled','pair25'),('rho_naive','pair25'),('rho_joint','rho_naive'),
              ('common_bias','pair25'),('staggered','same_loss'),('staggered','one25'),('blind','same_loss')]
    tests=pd.DataFrame([dict(treatment=x,control=y,**bootstrap(result[x],result[y],root=29645)) for x,y in controls])
    tests.to_csv(out/'pose-contrasts.csv',index=False)
    print(tests.round(4).to_string(index=False))
    dump(out/'pose-design.json',dict(seed=SEED,pose_noise=NOISE,bootstrap=29645,n=N,window_ms=[1500,3500],samples=200,
        family='chain. Simulated synchronous poses at zero lag, with identical isotropic SD 4 mm and 0.18 deg per component. IMU at 100 Hz. No UWB.',
        before='Identical 50 Hz pose A before tick 150. Pose opportunities every four ticks from tick 150. one50 uses B at the original slot plus two ticks, preserving the paired error samples.',
        note='Age gate at 80 ms affects held-time diagnostic only. Peaks include every state. NEES at tick 349 for all 15 dimensions. NIS divided by measurement dimension.',
        matched='pair25 uses independent A and B at the same capture. relabeled renames B without changing observations. rho cases use 0.90 correlation in corresponding tangent coordinates. common_bias adds 30 mm in X to both streams.',
        loss='same_loss drops both for the first second. staggered drops A first, then B. Each retains 50 of 100 potential captures. blind suppresses all fixes.',
        inputs='Time first, then draw then coordinate. A and B contain independent standard normals. Input rows provide capture tick, noise stream 0/1 and noise row. Timing rows contain ms, pose count and age in ms.'))
if __name__=='__main__':run()
