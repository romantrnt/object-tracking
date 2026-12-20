"""Ideal two-plane optical sweep geometry. No proprietary timing, calibration or decoding."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,NODES,folder,dump,skew,tr,mv,norm,unit,hit,TIP
from camera import look
from geometry import occulted
SEED=262070
OMEGA=2*np.pi*50.
SD=.5e-6
def rot(v):
    return Rotation.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(*v.shape[:-1],3,3)
def yaw(v):
    return rot(np.stack([v*0,v*0,v],-1))
def generate():
    rng=np.random.default_rng(SEED)
    df=pd.read_csv(RUN/'mujoco/rail.csv')
    times=df.time_s.values
    centre=times[10::20]
    stations=NODES[:4]
    cameras=np.stack([look(np.array([5.,5.,1.5]),a) for a in stations])
    # Four radially facing receptors around each of three rings.
    ang=np.deg2rad(np.tile([0.,90.,180.,270.],3)+np.repeat([10.,50.,-10.],4))
    axial=np.repeat([-.14,0.,.14],4)
    surface=np.c_[np.cos(ang),axial*0,np.sin(ang)]
    body=.021*surface+np.outer(axial,[0.,1.,0.])
    a,b,j=np.indices((4,2,12)).reshape(3,-1)
    scan=centre[:,None]+.001*(-7+2*a+8*b)
    ray=cameras[a,b];axis=cameras[a,2]
    times0=scan.copy()
    def real(t):
        x=np.interp(t,times,df.centre_m_x.values)
        theta=np.interp(t,times,df.yaw_rad.values)
        return np.stack([x,0*x+5,0*x+1.5],-1),yaw(theta)
    P,R=real(centre)
    for it in range(7):
        q,Q=real(times0)
        diode=q+mv(Q,body[j])
        delta=diode-stations[a]
        u=(delta*ray).sum(-1);v=(delta*axis).sum(-1)
        assert (v>0).all()
        phi=np.arctan2(u,v)
        residue=times0-(scan+phi/OMEGA)
        times0=times0-residue
    assert abs(residue).max()<1e-13
    assert (abs(times0-centre[:,None])<.01).all()
    assert (times0.min()>0) and (times0.max()<6)
    facing=(mv(Q,surface[j])*unit(-delta)).sum(-1)>.15
    clear=~occulted(diode,stations[a])
    noise=rng.normal(0,SD,size=times0.shape)
    xi=rng.standard_normal((len(centre),12))*np.repeat([.01,.02,.04,.02],3)
    rate=df[['angular_rate_'+k for k in 'xyz']].to_numpy()[10::20]+xi[:,9:]
    velocity=df[['velocity_mps_'+k for k in 'xyz']].to_numpy()[10::20]+xi[:,6:9]
    data=dict(centre=centre,station=a,plane=b,receptor=j,axis=axis,ray=ray,source=stations[a],local=body[j],
         face=facing,clear=clear,nominal=scan,measured=times0+noise,p0=P+xi[:,:3],r0=R@rot(xi[:,3:6]),vel=velocity,omega=rate)
    gold=dict(time=times0,point=diode,angle=phi,p=P,r=R,phase_equation_max_s=abs(residue).max())
    return data,gold

def predict(p,r,q,dt):
    body=mv(rot(dt[...,None]*q['omega'][:,None]),q['local'])
    d=p[:,None]+dt[...,None]*q['vel'][:,None]+mv(r[:,None],body)-q['source']
    u=(d*q['ray']).sum(-1);v=(d*q['axis']).sum(-1)
    gradient=(v[...,None]*q['ray']-u[...,None]*q['axis'])/(u*u+v*v)[...,None]
    Jrot=mv(skew(body),mv(tr(r)[:,None],gradient))
    return np.arctan2(u,v),np.concatenate([gradient,Jrot/.18],-1)

def derivative(q):
    p=q['p0'];r=q['r0'];dt=q['measured']-q['centre'][:,None]
    _,J=predict(p,r,q,dt)
    err=[]
    for i,v in enumerate(np.eye(6)*1e-6):
        h=[]
        for s in [1.,-1.]:
            h.append(predict(p+s*v[:3],r@rot(s*v[3:]/.18),q,dt)[0])
        err.append(abs((h[0]-h[1])/2.e-6-J[...,i]).max())
    assert max(err)<1.e-7
    return err

def fit(q,mask,stamp,moving):
    p,r=q['p0'].copy(),q['r0'].copy()
    dt=stamp-q['centre'][:,None] if moving else np.zeros_like(stamp)
    phi=OMEGA*(stamp-q['nominal'])
    for iteration in range(9):
        pred,H=predict(p,r,q,dt)
        A=np.where(mask[...,None],H,0.)
        b=np.where(mask,phi-pred,0.)
        U,S,Vh=np.linalg.svd(A,full_matrices=False)
        rank=(S>S[:,:1]*1e-8).sum(-1)
        ok=rank==6
        step=mv(tr(Vh),np.divide(mv(tr(U),b),S,out=np.zeros_like(S),where=ok[:,None]))
        if iteration==8:break
        step*=np.minimum(1,.05/np.maximum(norm(step),1e-12))[:,None]
        p+=step[:,:3]
        r=r@rot(step[:,3:]/.18)
    rms=np.sqrt((b*b).sum(-1)/np.maximum(1,mask.sum(-1)))
    converged=(norm(step)<1e-5)&ok
    return p,r,rank,converged,rms,S

def run():
    out=folder('sweeps');q,g=generate()
    deriv=derivative(q)
    np.savez_compressed(out/'input.npz',**q)
    np.savez_compressed(out/'truth.npz',**g)
    a=q['station'];j=q['receptor']
    open_=q['face'];screen=open_&q['clear']
    assert screen.sum()<open_.sum()
    tag=q['measured'];bad=tag+4e-6*(a==2)
    truth=g['p']+g['r']@TIP;ref=hit(truth,g['r'][...,1])
    specs=[('open',open_,tag,True),('grouped',open_,tag,False),('screen',screen,tag,True),
       ('two',screen&np.isin(a,[0,2]),tag,True),('one',open_&(a==2),tag,True),
       ('offset',screen,bad,True),('grip',screen&(j//4!=1),tag,True),('rear',screen&(j//4==0),tag,True),
       ('covered',screen&False,tag,True)]
    all_rows=[];results=[];trace={}
    for name,mask,arrival,moving in specs:
        p,r,rank,ok,rms,S=fit(q,mask,arrival,moving)
        tip=p+r@TIP
        error=np.where(ok,norm(tip-truth)*1000,np.nan)
        wall=np.where(ok,norm(hit(tip,r[...,1])-ref)*1000,np.nan)
        angle=np.where(ok,Rotation.from_matrix(tr(g['r'])@r).magnitude()*180/np.pi,np.nan)
        trace[name+'_mask']=mask
        trace[name+'_p']=np.where(ok[:,None],p,np.nan)
        trace[name+'_r']=np.where(ok[:,None,None],r,np.nan)
        all_rows.append(pd.DataFrame(dict(case=name,t_s=q['centre'],events=mask.sum(-1),rank=rank,accepted=ok,
            min_singular_per_m=S[:,-1],rms_mrad=np.where(ok,1000*rms,np.nan),tip_mm=error,angle_deg=angle,wall_mm=wall)))
        quant=lambda x:np.percentile(x[np.isfinite(x)],95) if np.isfinite(x).any() else np.nan
        results.append([name,int(mask.sum()),int((rank==6).sum()),int(ok.sum()),int((error<=20).sum()),int(np.isfinite(wall).sum()),
            int((wall<=20).sum()),quant(error),quant(angle),quant(wall)])
    f=pd.DataFrame(results,columns='case events full_rank converged tip_20 hits wall_20 tip95_mm rotation95_deg wall95_mm'.split())
    print(f.round(3).to_string(index=False))
    assert f.iloc[-1].converged==0 and f.iloc[0].converged>0
    f.to_csv(out/'summary.csv',index=False)
    pd.concat(all_rows).to_csv(out/'frames.csv',index=False)
    np.savez_compressed(out/'fit.npz',**trace)
    dump(out/'settings.json',dict(simulation='Ideal orthogonal sweep planes, not a commercial device implementation',
        seed=SEED,omega_rad_s=OMEGA,sigma_s=SD,frame_period_s=.020,phase_bias_s=4e-6,
        time_basis='s relative to rail motion. 4 upper stations. Plane 0 is horizontal angular coordinate. Plane 1 is vertical.',
        input_layout='300 rows by 96 candidate hits. Zero-based station, plane and receptor. Time plus Gaussian noise. Missing events controlled by separate mask arrays. Suppressed events do not enter residuals.',
        prior_sds='10 mm position, 20 mrad attitude for initialization only. Velocity 40 mm/s, angular rate 20 mrad/s per axis. Independent Gaussian perturbations to simulation reference.',
        convergence='Eight clipped Gauss-Newton iterations, 180 mm angular scale, rank threshold 1e-8 relative, final proposed step below 10 micrometres.',
        derivative_max_by_axis=deriv,root_max_s=g['phase_equation_max_s']))
if __name__=='__main__':run()
