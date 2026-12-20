"""Four deterministic evaluation controls. No human data and no inferred skeleton.
Use the MIT evaluation functions from Nguyen, Gian & Nguyen, SemPose-Fi.
"""
from common import *
from sem_metrics import calculate_error,compute_pck_torso
import pandas as pd
def joints():
    # Synthetic 17 control landmarks (metres). Hip-to-opposite-shoulder is 0.60 m.
    a=np.sqrt(.6**2-.30**2)+.95
    return np.array([[5.,4.6,.95],[5.1,4.6,.95],[5.12,4.62,.5],[5.16,4.64,.08],
              [4.9,4.6,.95],[4.88,4.6,.5],[4.87,4.67,.08],[5.,4.6,1.2],[5.,4.6,a],
              [5.,4.62,1.58],[5.,4.64,1.73],[4.8,4.6,a],[4.72,4.64,1.17],[4.67,4.76,.95],
              [5.2,4.6,a],[5.28,4.79,1.29],[5.20,5.,1.38]])
def task(a,deg):
    wrist=a[16]
    rad=np.deg2rad(deg)
    beam=np.array([np.sin(rad),np.cos(rad),0.])
    tip=wrist+.18*beam
    return np.r_[tip,hit(tip,beam)]
def generate():
    d=folder('wifi')
    true=joints();ref=task(true,0.)
    poses=[];rows=[]
    for name,motion,deg in [('exact',0.,0.),('all',.10,0.),('wrist',.08,0.),('yaw',0.,1.)]:
        a=true.copy()
        if name=='wrist':a[16,0]+=motion
        else:a[:,0]+=motion
        poses.append(a)
        p,b,_,_=calculate_error(a[None],true[None],align=False)
        pck=compute_pck_torso(a[None],true[None],thresholds=(.5,),align=False,dataset='mmfi-csi')[0]
        e=task(a,deg)-ref
        rows.append(dict(test=name,wrist_shift_mm=1000*motion,yaw_deg=deg,mpjpe_mm=1000*p.item(),
                   pa_mpjpe_mm=1000*b.item(),pck50=pck,tip_mm=1000*norm(e[:3]),wall_mm=1000*norm(e[3:])))
    z=pd.DataFrame(rows)
    assert np.allclose(z.mpjpe_mm,[0,100,80/17,0],atol=1e-10) and np.allclose(z.pck50,100)
    assert np.allclose(z.wall_mm,[0,100,80,5000*np.tan(np.pi/180)])
    assert z.pa_mpjpe_mm.iloc[1]<1.e-9
    print(z.round(4).to_string(index=False))
    z.to_csv(d/'keypoint-control.csv',index=False,float_format='%.12g')
    np.savez_compressed(d/'landmarks.npz',reference=true,controls=poses)
if __name__=='__main__':generate()
