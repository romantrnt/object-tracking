"""An end-to-end transfer test: MJCF mechanics -> OpenCV -> delayed navigation."""
from dataclasses import replace,asdict
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,G,NODES,TAG,TIP,folder,dump,tr,norm,mv,hit
from synthetic import create,motion,Sensors,Truth
from navigation import score,standard
from camera import triangulate,rigid
from pixels import lens_models,optimize
import sqrt_filter as sf
T=421;N=32;SEED=100347;SEED_CV=570006;H=.01
def measures(df,k):return df[[k+'_'+c for c in 'xyz']].to_numpy()
def dynamic():
    f=pd.read_csv(RUN/'mujoco/rail.csv')
    R=Rotation.from_quat(f[['attitude_wxyz_'+x for x in 'xyzw']].to_numpy()).as_matrix()
    p=measures(f,'centre_m');v=measures(f,'velocity_mps')
    obs=measures(f,'specific_force');omega=measures(f,'angular_rate')
    left=np.column_stack([obs[:-1:10],omega[:-1:10]])
    mean=np.column_stack([obs[:-1],omega[:-1]]).reshape(-1,10,6).mean(1)
    mid=np.column_stack([obs[5::10],omega[5::10]])
    # Midpoint integration of local rotation at 1 kHz. Trapezoid on force endpoints after rotation.
    # No world attitudes are used for this reduction.
    acc=np.zeros_like(mean[:,:3]);dr=np.tile(np.eye(3),(len(mean),1,1))
    for j in range(10):
        a=slice(j,-1,10);b=slice(j+1,None,10)
        acc+=.05*mv(dr,obs[a])
        dr=dr@sf.rot_jac(.0005*(omega[a]+omega[b]))[0]
        acc+=.05*mv(dr,obs[b])
    transported=np.column_stack([acc,sf.log3(dr)/H])
    controls={'first':left,'mean':mean,'midpoint':mid,'rotate':transported}
    return p[::10],v[::10],R[::10],controls

def integrate(p,v,r,controls,out):
    reports=[]
    for method,m in controls.items():
        pos=np.empty_like(p);vel=np.empty_like(v);rot=np.empty_like(r)
        pos[0]=p[0];vel[0]=v[0];rot[0]=r[0]
        step=Rotation.from_rotvec(m[:,3:]*H).as_matrix()
        for i in range(len(m)):
            acc=rot[i]@m[i,:3]+G
            vel[i+1]=vel[i]+acc*H
            pos[i+1]=pos[i]+.5*(vel[i]+vel[i+1])*H
            rot[i+1]=rot[i]@step[i]
        tip=norm(pos+rot@TIP-p-r@TIP)*1e3
        ang=np.rad2deg(norm(sf.log3(tr(r)@rot)))
        reports.append(pd.DataFrame(dict(method=method,t_ms=np.arange(len(p))*10,tip_mm=tip,angle_deg=ang,velocity_error=norm(v-vel))))
    table=pd.concat(reports)
    table.to_csv(out/'preintegration.csv',index=False)
    summary=table.groupby('method').agg(tip_peak_mm=('tip_mm','max'),max_angle_deg=('angle_deg','max'),max_dv_mps=('velocity_error','max'))
    summary.to_csv(out/'preintegration-summary.csv')
    print(summary.to_string())
    assert summary.loc['rotate','tip_peak_mm']<.15

def sample_cameras(p,r,out):
    d=np.load(RUN/'camera/centroids.npz')
    cam=lens_models()
    local=d['led_local_m'];good=d['visible'][:T]
    pix=d['uv_gold_px'][:T]
    samples=[];saved=[]
    for i,child in enumerate(np.random.SeedSequence(SEED_CV).spawn(N)):
        measured=pix+np.random.default_rng(child).normal(0,.18,pix.shape)
        xyz,valid=triangulate(measured,good,cam)
        P,R,_,ok=rigid(xyz,valid,local)
        assert ok.all()
        P,R,_,_=optimize(measured,good,local,cam,P,R)
        samples.append(np.column_stack([P,Rotation.from_matrix(R).as_quat()]))
        if i==0:saved.append(measured)
    arr=np.stack(samples,axis=1)
    # Separate training motion segment and independent random seed for optical weighting.
    old=np.load(RUN/'camera/direct-poses.npz')
    cpos=old['screen_p_m'][T:]-p[T:]
    cang=sf.log3(tr(r[T:])@old['screen_R'][T:])
    sd=np.sqrt(np.mean(cpos**2,axis=0));deg=np.rad2deg(np.sqrt(np.mean(cang**2,axis=0)))
    np.savez_compressed(out/'centroid-poses.npz',poses=arr,first_pixels_px=saved[0],mask=good,
        fit_pos_error_m=cpos,fit_angle_error_rad=cang,ir_sd_m=sd,ir_sd_deg=deg)
    print('Disjoint optical calibration',sd*1000,'mm',deg,'deg')
    return arr,tuple(sd),tuple(deg)
def inject(p,v,r,controls,arr,out):
    truth,z=create('chain',N,SEED)
    _,_,_,f,w=motion('chain',T)
    errors=z.imu-np.column_stack([f[:T-1],w[:T-1]])[:,None]
    new_ir=z.ir.copy();new_lh=z.lh.copy()
    for buf in [new_ir,new_lh]:
        buf[:,:,:3]+=(p[:T]-truth.p[:T])[:,None]
        old=Rotation.from_quat(buf[:,:,3:].reshape(-1,4)).as_matrix().reshape(T,N,3,3)
        R=(r[:T]@tr(truth.r[:T]))[:,None]@old
        buf[:,:,3:]=Rotation.from_matrix(R.reshape(-1,3,3)).as_quat().reshape(T,N,4)
    def ranges(x,q):return norm((x[:T]+q[:T]@TAG)[:,None]-NODES)
    radio=z.range_m+(ranges(p,r)-ranges(truth.p,truth.r))[:,None]
    common=Sensors(z.p0-truth.p[0]+p[0],z.v0-truth.v[0]+v[0],r[0]@truth.r[0].T@z.r0,
        controls['rotate'][:T-1,None]+errors,new_ir,new_lh,radio)
    archive={**vars(common),'ir_pixels':arr,'imu_first':controls['first'][:T-1,None]+errors}
    np.savez_compressed(out/'rig-sensors.npz',**archive)
    known=Truth(p[:T+3],v[:T+3],r[:T+3],truth.ba,truth.bg)
    np.savez_compressed(out/'rig-truth.npz',**vars(known))
    return known,common,archive['imu_first']

def run():
    out=folder('transfer');p,v,r,methods=dynamic()
    integrate(p,v,r,methods,out)
    arr,sd,deg=sample_cameras(p,r,out)
    known,common,first=inject(p,v,r,methods,arr,out)
    reports=[];trials=[];plans=[]
    for name,mode,imode,acc in [
        ('coast','inertial','pose','rotate'),('ranges','ranges','pose','rotate'),
        ('first_imu','ranges','pose','first'),('clear','visible','pose','rotate'),
        ('pixels_clear','visible','raw','rotate'),('pixels_tuned','visible','tuned','rotate'),
        ('pixels_only','ir','tuned','rotate'),('pixels_blackout','inertial','tuned','rotate'),
        ('pixels_ranges','ranges','tuned','rotate'),('untuned_ranges','ranges','raw','rotate'),
        ('pixels_gate','gate','tuned','rotate'),('pixels_biased','biased','tuned','rotate')]:
        config=replace(standard('chain',mode),mode=name)
        if imode=='tuned':config=replace(config,ir_sd=sd,ir_deg=deg)
        z=replace(common,ir=arr if imode!='pose' else common.ir,imu=first if acc=='first' else common.imu)
        data=score(known,z,config,checks=(155,351) if name=='pixels_ranges' else ())
        summ=data['summary'];print(name,round(summ['median_peak_mm'],3),summ['pass_count'],round(summ['mean_nees'],2),flush=True)
        reports.append(summ);plans.append(dict(plan=asdict(config),optics=imode,imu=acc))
        trials.append(data['by_seed'].assign(mode=name))
        if name in ('pixels_ranges','pixels_clear','pixels_tuned','pixels_blackout','pixels_gate'):
            np.savez_compressed(out/(name+'.npz'),**data['trace'],all_tip_mm=data['errors']['tip_mm'])
    pd.DataFrame(reports).to_csv(out/'summary.csv',index=False);pd.concat(trials).to_csv(out/'draws.csv',index=False)
    dump(out/'setup.json',dict(plans=plans,draws=N,noise_seed=SEED,centroid_seed=SEED_CV,
        trajectory='MuJoCo rail [0,4.20]s plus truth 30 ms. Optical weight fit on [4.21,6.00]s of a separate pixel draw, offline.',
        clocks='100 Hz IMU aggregated from 1 kHz. Pose schedules 50,25 Hz and ranges 10 Hz. Same optical capture gap as chain.',
        raw='rig-sensors contains dense arrays for counterfactuals. p0 v0 r0 per draw. time/draw dimensions. IMU intervals end at ticks 1..420. Poses [m,xyzw]. See raw/chain_schema.json in the run.',
        treatment='The camera sees the screen during the entire motion. The imposed gap additionally disables external pose delivery at capture. Lighthouse still uses synthetic pose noise. UWB is numeric range noise on simulated antenna distances.'))
if __name__=='__main__':run()
