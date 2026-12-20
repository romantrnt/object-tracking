"""Image-coordinate experiment with a surveyed constellation and a moving MJCF fixture.
The generated pixels are centroid measurements conditioned on correct LED identity.
No physical images or performance claims enter this model.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd
import cv2 as cv
from scipy.spatial.transform import Rotation
from common import NODES,TIP,folder,RUN,dump,tr,norm,unit,mv,hit

WIDTH,HEIGHT=1920,1200
K=np.array([[1370.,0.,962.],[0.,1376.,594.],[0.,0.,1.]])
D=np.array([-.174,.045,.0008,-.00055,0.])
SEED=440719
cv.setNumThreads(1)
def look(at,origin):
    front=unit(at-origin)
    up=np.array([0.,0.,1.]) if abs(front[2])<.99 else np.array([0.,1.,0.])
    right=unit(np.cross(front,up));down=np.cross(front,right)
    rot=np.stack([right,down,front])
    assert abs(np.linalg.det(rot)-1)<1e-12
    return rot

@dataclass
class Camera:
    K:np.ndarray
    D:np.ndarray
    C:np.ndarray
    a:np.ndarray
    def project(self,points):
        local=(points-self.a)@self.C.T
        flat=np.ascontiguousarray(local.reshape(-1,3),dtype=np.float64)
        pix=cv.projectPoints(flat,np.zeros(3),np.zeros(3),self.K,self.D)[0].reshape(*local.shape[:-1],2)
        valid=(local[...,2]>.3)&(pix>1).all(-1)&(pix<[WIDTH-1,HEIGHT-1]).all(-1)
        return pix,valid
    def rays(self,pixels):
        shape=pixels.shape[:-1]
        flat=np.ascontiguousarray(pixels.reshape(-1,2),dtype=np.float64)
        uv=cv.undistortPoints(flat,self.K,self.D).reshape(-1,2)
        return unit(np.column_stack([uv,np.ones(len(uv))])@self.C).reshape(*shape,3)

def calibrate(rng,out):
    """One shared synthetic lens. Estimate intrinsics using an independent moving board."""
    board=np.mgrid[-4:5,-2.5:3.5].T.reshape(-1,2)*.04
    pts=np.column_stack([board,np.zeros(len(board))]).astype(np.float32)
    lens=Camera(K,D,np.eye(3),np.zeros(3))
    boards=[];images=[];poses=[]
    for attempt in range(200):
        c=rng.uniform([-.49,-.25,.82],[.49,.25,1.46])
        r=Rotation.from_euler('xyz',rng.uniform([-.55,-.55,-.45],[.55,.55,.45])).as_matrix()
        pixels,vis=lens.project(pts@r.T+c)
        if not vis.all():continue
        boards.append(pts.copy())
        images.append(np.float32(pixels+rng.normal(0,.12,pixels.shape)))
        poses.append(np.column_stack([r,c]))
        if len(images)==26:break
    assert len(images)==26
    rms,k,d,_,_=cv.calibrateCamera(boards,images,(WIDTH,HEIGHT),None,None,flags=cv.CALIB_FIX_K3)
    d=d.ravel()
    # A disjoint 3D survey. All stations calibrated before inserting the screen.
    known=rng.uniform([.5,.5,.35],[9.5,9.5,2.65],size=(340,3))
    # N9 looks nearly vertically down. Reserve an independent central survey volume.
    center=rng.uniform([4.2,4.35,.50],[5.8,5.65,1.75],size=(160,3))
    known=np.vstack([known,center])
    control=known+rng.normal(0,.0002,known.shape)
    truth=[];fit=[];stats=[];raw=[];safe=[]
    for i,a in enumerate(NODES):
        R=look(np.array([5.,5.,1.5]),a)
        cam=Camera(K,D,R,a)
        truth.append(cam)
        uv,mask=cam.project(known)
        uv+=rng.normal(0,.16,uv.shape)
        ok=mask&(norm(known-a)>1.)
        train=ok&(np.arange(len(known))%4!=0)
        test=ok&~train
        assert train.sum()>24 and test.sum()>8,(i+1,train.sum(),test.sum())
        ret,w,t=cv.solvePnP(control[train],uv[train],k,d,flags=cv.SOLVEPNP_ITERATIVE)
        assert ret
        C=cv.Rodrigues(w)[0]
        estimated=Camera(k,d,C,-C.T@t.ravel())
        fit.append(estimated)
        e=norm(estimated.project(control)[0]-uv)
        rmse=lambda m:np.sqrt((e[m]**2).mean())
        stats.append([i+1,int(train.sum()),int(test.sum()),rmse(train),rmse(test),norm(a-estimated.a)*1e3,
            Rotation.from_matrix(R@C.T).magnitude()*1e3])
        raw.append(np.where(ok[:,None],uv,np.nan));safe.append(train)
    stats=pd.DataFrame(stats,columns='node fitted held_out fit_rms_px test_rms_px origin_error_mm rotation_error_mrad'.split())
    stats.to_csv(out/'survey.csv',index=False)
    assert stats.test_rms_px.max()<1.0
    np.savez_compressed(out/'calibration.npz',board_m=pts,board_uv_px=images,board_pose=poses,
        control_m=control,control_gold_m=known,control_uv_px=raw,fit_mask=safe,K_gold=K,D_gold=D,K=k,D=d,
        a_gold_m=NODES,a_m=[s.a for s in fit],C_gold=[s.C for s in truth],C=[s.C for s in fit])
    print('Board RMS (px)',rms,'held-out range',stats.test_rms_px.min(),stats.test_rms_px.max())
    return truth,fit,dict(board_rms_px=rms,K_estimate=k,D_estimate=d,K_true=K,D_true=D,
        model='Shared Brown-Conrady lens with k3 fixed to zero. Separate 3D control points before screen, 340 room-wide and 160 near the centre, every fourth point withheld.',
        image_wh=[WIDTH,HEIGHT],board_frames=len(images),grid_step_m=.04,board_corner_sd_px=.12,survey_sd_m=.0002,control_sd_px=.16)

def fixtures(which='rail'):
    d=np.load(RUN/'mujoco'/(which+'-optics.npz'))
    df=pd.read_csv(RUN/'mujoco'/(which+'.csv')).iloc[::10]
    p=df[['centre_m_'+x for x in 'xyz']].to_numpy()
    R=Rotation.from_quat(df[['attitude_wxyz_'+x for x in 'xyzw']].to_numpy()).as_matrix()
    # Known mechanical drawing, not a point fit to the trajectory.
    axial=np.array([9,31,56,87,18,38,67,78])
    az=np.deg2rad([20,149,276,87,217,345,61,205])
    loc=np.stack([.021*np.cos(az),-.18+.0036*axial,.021*np.sin(az)],axis=1)
    lights=d['leds_m']
    np.testing.assert_allclose(loc@tr(R)+p[:,None],lights,atol=2e-9,rtol=0)
    return d['time_s'],p,R,axial,loc,lights,d['visible']

def triangulate(uv,ok,cams):
    """Unweighted closest point to visible undistorted rays, excluding near-parallel solutions."""
    b=np.stack([cam.rays(uv[:,:,i]) for i,cam in enumerate(cams)],axis=2)
    origins=np.stack([cam.a for cam in cams])
    F=(np.eye(3)-b[...,None]*b[...,None,:])*ok[...,None,None]
    B=F.sum(2)
    rhs=(F@origins[...,None]).sum(2)
    valid=(ok.sum(2)>=2)&(np.linalg.eigvalsh(B)[...,0]>.015)
    xyz=np.full(B.shape[:2]+(3,),np.nan)
    xyz[valid]=np.linalg.solve(B[valid],rhs[valid])[...,0]
    return xyz,valid

def rigid(lights,good,model):
    """Fit the mapped labels and correct the reflection. No attitude prior."""
    c=good.sum(1)
    m=np.where(good[...,None],model,0).sum(1)/np.maximum(c[:,None],1)
    q=np.where(good[...,None],lights,0).sum(1)/np.maximum(c[:,None],1)
    M=model-m[:,None]
    X=np.where(good[...,None],lights-q[:,None],0.)
    U,S,Vt=np.linalg.svd(tr(X)@M)
    U[:,:,2]*=np.sign(np.linalg.det(U@Vt))[:,None]
    r=U@Vt
    p=q-mv(r,m)
    err=norm(lights-(model@tr(r)+p[:,None]))
    rms=np.sqrt(np.nansum(err**2,axis=1)/np.maximum(c,1))
    ok=(c>=3)&(S[:,1]>1e-7)
    return p,r,rms,ok

def main():
    out=folder('camera');rng=np.random.default_rng(SEED)
    cams,fit,meta=calibrate(rng,out)
    time,p,R,axis,loc,led,los=fixtures()
    normal=unit(loc*[1,0,1])@tr(R)
    cosine=np.sum(unit(NODES-led[:,:,None])*normal[:,:,None],axis=-1)
    views=[s.project(led) for s in cams]
    uv=np.stack([pair[0] for pair in views],axis=2)
    inside=np.stack([pair[1] for pair in views],axis=2)
    measured=uv+rng.normal(0,.18,uv.shape)
    facing=inside&(cosine>0.05)
    visible=los&facing
    grip=~((axis>=28)&(axis<=72))
    wrap=~((axis>=10)&(axis<=80))
    np.savez_compressed(out/'centroids.npz',time_s=time,uv_px=measured,uv_gold_px=uv,screen_clear=los,
        inside=inside,emission_cosine=cosine,visible=visible,grip_free=grip,wrap_free=wrap,led_local_m=loc)
    shifted=[Camera(s.K,s.D,s.C,s.a+[.03,0,0]) for s in fit]
    plain=[Camera(s.K,np.zeros(5),s.C,s.a) for s in fit]
    tables=[];traces=[];records={}
    cases=[
      ('exact',uv,visible,cams),('open',measured,facing,fit),('correct_KRt',measured,visible,cams),
      ('screen',measured,visible,fit),('grip',measured,visible&grip[None,:,None],fit),
      ('wrap',measured,visible&wrap[None,:,None],fit),('no_distortion',measured,visible,plain),
      ('survey_shift',measured,visible,shifted),('identity',measured,visible,fit),('identity_gate',measured,visible,fit)]
    for name,pix,mask,cal in cases:
        xyz,valid=triangulate(pix,mask,cal)
        swap=np.zeros(len(time),bool)
        if name.startswith('identity'):
            # Deliberate downstream label exchange after triangulation during a one-second interval.
            for i in np.flatnonzero((time>=2.0)&(time<3.0)):
                ids=np.flatnonzero(valid[i])
                if len(ids)>=3:
                    lo=ids[np.argmin(axis[ids])];hi=ids[np.argmax(axis[ids])]
                    xyz[i,[lo,hi]]=xyz[i,[hi,lo]]
                    swap[i]=True
        centre,rot,fit_rms,accepted=rigid(xyz,valid,loc)
        if name=='identity_gate':accepted&=fit_rms<.003
        centre[~accepted]=np.nan;rot[~accepted]=np.nan
        tip=centre+rot@TIP; ref=p+R@TIP
        err=norm(tip-ref)*1e3
        w=hit(tip,rot[...,1]);gold=hit(ref,R[...,1])
        wall=norm(w-gold)*1e3
        angle=np.full(len(time),np.nan)
        if accepted.any():
            angle[accepted]=np.rad2deg(Rotation.from_matrix(tr(R[accepted])@rot[accepted]).magnitude())
        def quant(e,k):
            v=e[np.isfinite(e)]
            return np.percentile(v,k) if len(v) else np.nan
        row=[name,len(time),np.min(valid.sum(1)),np.median(valid.sum(1)),accepted.sum(),(~accepted).sum(),
            (err>20).sum(),np.count_nonzero(~accepted|(err>20)),quant(err,50),quant(err,95),quant(err,100),
            quant(wall,95),(~np.isfinite(wall)).sum(),quant(angle,95),quant(fit_rms[accepted],95)*1000,swap.sum()]
        tables.append(row)
        records[name+'_p_m']=centre;records[name+'_R']=rot;records[name+'_valid']=accepted
        traces.append(pd.DataFrame(dict(case=name,t_s=time,leds=valid.sum(1),valid=accepted,swapped=swap,tip_mm=err,
            angle_deg=angle,wall_mm=wall,rigid_rms_mm=1e3*fit_rms)))
    summary=pd.DataFrame(tables,columns='case n min_led med_led valid missing over20 failed tip_med_mm tip_p95_mm tip_max_mm wall_p95_mm missing_wall angle_p95_deg shape_p95_mm swapped'.split())
    print(summary.round(4).to_string(index=False))
    summary.to_csv(out/'summary.csv',index=False);pd.concat(traces).to_csv(out/'frames.csv',index=False)
    np.savez_compressed(out/'poses.npz',time_s=time,**records)
    dump(out/'model.json',dict(seed=SEED,opencv=cv.__version__,calibration=meta,centroid_sd_px=.18,
        path='MuJoCo rail at 100 Hz including t=0 and t=6, synthetic, no exposure integration',
        condition='Projection in bounds, outward radial LED cosine >0.05 and screen line of sight. Missing slots remain NaN.',
        mask='Grip hides 28..72 percent of body length. Wrap hides 10..80 percent. Valid LED needs two rays and min information eigenvalue >0.015.',
        position='At least three mapped, noncollinear 3D markers. SVD singular value #2 >1e-7 m². 3 mm RMS gate for identity_gate only.',
        identity='Swap the two most axially distant available labels at 2 <= t < 3 s after triangulation. This is a severe fault injection.'))
    assert summary.iloc[0].valid>0 and summary.iloc[0].tip_max_mm<1e-3
    assert summary.loc[summary['case']=='wrap','valid'].item()==0
    np.testing.assert_allclose(records['survey_shift_p_m'],records['screen_p_m']+[.03,0.,0.],atol=1e-9,equal_nan=True)
if __name__=='__main__':main()
