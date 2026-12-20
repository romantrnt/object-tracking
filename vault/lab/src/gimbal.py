"""Three-axis, passively driven calibration cradle and a noisy pivot experiment."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
import mujoco as mj
from common import folder,dump,hit,mv,norm,tr,unit,G,RUN
from physics import vec
SEED=23430
LEVER=np.array([.0032,.179,.0017])
CENTRE=np.array([5.,5.,1.5])

def ring(i,j,r,length,mass,width,material):
    th=np.linspace(0,2*np.pi,length+1)
    v=np.zeros((length+1,3));v[:,i]=r*np.cos(th);v[:,j]=r*np.sin(th)
    pieces=[]
    for k,(a,b) in enumerate(zip(v,v[1:])):
        col=material if k%(length//4) else 'brass'
        pieces.append(f'<geom type="capsule" fromto="{vec(a)} {vec(b)}" size="{width}" material="{col}" mass="{mass/length:.12f}"/>')
    return '\n'.join(pieces)

def shaft(axis,r1,r2,size,mat='steel'):
    a=np.eye(3)[axis]
    return '\n'.join(f'<geom type="cylinder" fromto="{vec(a*sg*r1)} {vec(a*sg*r2)}" size="{size}" mass=".008" material="{mat}"/>' for sg in [1,-1])
def make():
    marks=[]
    for i,t in enumerate(np.linspace(0,2*np.pi,60,endpoint=False)):
        d=np.array([np.cos(t),np.sin(t),0])
        start=CENTRE+[0,0,-.595]+d*(.271 if i%5==0 else .285)
        end=CENTRE+[0,0,-.595]+d*.303
        marks.append(f'<geom type="capsule" fromto="{vec(start)} {vec(end)}" size=".0017" material="brass"/>')
    for i in [-1,1]:
        for j in [-1,1]:
            marks.append(f'<geom type="cylinder" pos="{5+i*.36} {5+j*.36} .87" size=".025 .019" material="steel"/>')
    led=[]
    for u,deg in [(9,20),(31,149),(56,276),(87,87),(18,217),(38,345),(67,61),(78,205)]:
        a=np.deg2rad(deg)
        led.append(f'<site type="sphere" pos="{vec([.021*np.cos(a),-.36+.0036*u,.021*np.sin(a)])}" size=".005" rgba=".33 .93 1 1"/>')
    return f'''<mujoco model="Object Tracking • Three-axis calibration cradle">
  <compiler angle="radian" inertiafromgeom="true"/>
  <option timestep=".001" integrator="RK4" gravity="0 0 -9.80665"/>
  <statistic center="5 5 1.43" extent="1.72"/>
  <visual>
    <global azimuth="130" elevation="-26" offwidth="1280" offheight="800"/>
    <quality shadowsize="2048"/>
    <headlight ambient=".44 .44 .44" diffuse=".7 .7 .7" specular=".6 .6 .6"/>
    <map znear=".005" zfar="40"/>
  </visual>
  <asset>
    <texture name="grid" type="2d" builtin="checker" width="512" height="512" rgb1=".115 .148 .192" rgb2=".139 .181 .227" mark="edge" markrgb=".28 .33 .36"/>
    <material name="tile" texture="grid" texrepeat="8 8" reflectance=".08"/>
    <material name="ceramic" rgba=".91 .90 .86 1" specular=".35"/>
    <material name="black" rgba=".074 .093 .12 1"/>
    <material name="brass" rgba=".96 .63 .18 1" specular=".74"/>
    <material name="blue" rgba=".135 .405 .68 1" specular=".5"/>
    <material name="steel" rgba=".54 .615 .69 1" specular=".72"/>
    <material name="green" rgba=".18 .61 .43 1" specular=".48"/>
    <material name="violet" rgba=".56 .39 .81 1" specular=".5"/>
  </asset>
  <default><geom contype="0" conaffinity="0" condim="1"/></default>
  <worldbody>
    <light pos="4 3.4 4" dir=".25 .42 -1" diffuse=".79 .79 .79"/>
    <geom type="plane" pos="5 5 .78" size="3 3 .1" material="tile"/>
    <geom type="box" pos="5 5 .83" size=".412 .412 .046" material="black"/>
    <geom type="cylinder" pos="5 5 .89" size=".316 .014" material="black"/>
    {''.join(marks)}
    <geom type="cylinder" pos="5 5 .91" size=".178 .006" material="brass"/>
    <geom type="cylinder" pos="5 5 .929" size=".147 .02" material="steel"/>
    <geom type="cylinder" pos="5 5 .98" size=".052 .043" material="black"/>
    <geom type="cylinder" pos="5 5 1.016" size=".028 .013" material="brass"/>
    <body name="azimuth" pos="5 5 1.5">
      <joint name="yaw" axis="0 0 1" stiffness=".43" damping=".018" springref=".55" armature=".0006"/>
      {ring(0,2,.47,64,.22,.012,'blue')}
      {shaft(0,.418,.49,.017)}
      {shaft(0,.45,.48,.028,'black')}
      <body name="elevation">
        <joint name="pitch" axis="1 0 0" stiffness=".65" damping=".009" springref="-.39" armature=".0005"/>
        {ring(0,1,.43,64,.15,.010,'green')}
        {shaft(1,.38,.45,.015)}
        {shaft(1,.411,.439,.024,'black')}
        <body name="axial">
          <joint name="roll" axis="0 1 0" stiffness=".31" damping=".0018" springref="1.31" armature=".0005"/>
          {ring(1,2,.39,64,.094,.009,'violet')}
          <geom type="cylinder" fromto="0 -.391 0 0 -.36 0" size=".009" material="steel" mass=".012"/>
          <geom type="cylinder" fromto="0 -.36 0 0 0 0" size=".020" material="ceramic" mass=".22"/>
          <geom type="cylinder" fromto="0 -.345 0 0 -.29 0" size=".0204" material="black" mass="0"/>
          <geom type="cylinder" fromto="0 -.266 0 0 -.254 0" size=".02065" material="violet" mass="0"/>
          <geom type="cylinder" fromto="0 -.189 0 0 -.17 0" size=".02065" material="brass" mass="0"/>
          <geom type="cylinder" fromto="0 -.069 0 0 -.01 0" size=".0204" material="blue" mass="0"/>
          <geom type="cylinder" fromto="0 -.01 0 0 0 0" size=".0206" material="brass" mass="0"/>
          <geom type="cylinder" fromto="0 .39 0 0 .277 0" size=".008" material="steel" mass=".009"/>
          <geom type="cylinder" fromto="0 .258 0 0 .342 0" size=".037" material="black" mass=".137015"/>
          <geom type="cylinder" fromto="0 .289 0 0 .311 0" size=".0374" material="brass" mass="0"/>
          {''.join(led)}
          <site name="pivot" pos="0 0 0" size=".009" rgba=".99 .46 .24 1"/>
          <site name="tracker" pos="{vec(-LEVER)}" size=".003" rgba="1 .70 .12 1"/>
          <site name="tag" pos="0 -.26 0" size=".003" rgba=".55 .33 .88 1"/>
        </body>
      </body>
    </body>
  </worldbody>
  <sensor>
    <framepos name="centre_m" objtype="site" objname="tracker"/>
    <framequat name="attitude_wxyz" objtype="site" objname="tracker"/>
    <framelinvel name="velocity_mps" objtype="site" objname="tracker"/>
    <framepos name="tip_m" objtype="site" objname="pivot"/>
    <framepos name="tag_m" objtype="site" objname="tag"/>
    <accelerometer name="specific_force" site="tracker"/>
    <gyro name="angular_rate" site="tracker"/>
    <accelerometer name="pivot_force" site="pivot"/>
    <jointpos name="yaw_rad" joint="yaw"/>
    <jointpos name="pitch_rad" joint="pitch"/>
    <jointpos name="roll_rad" joint="roll"/>
  </sensor>
</mujoco>'''
def simulate():
    out=folder('mujoco')
    path=out/'cradle.xml';path.write_text(make())
    model=mj.MjModel.from_xml_path(str(path))
    state=mj.MjData(model)
    data=np.zeros((10001,model.nsensordata));energy=[]
    for i in range(len(data)):
        mj.mj_forward(model,state)
        data[i]=state.sensordata
        mj.mj_energyPos(model,state);mj.mj_energyVel(model,state)
        energy.append(state.energy.sum())
        if i+1<len(data):mj.mj_step(model,state)
    df={'time_s':.001*np.arange(len(data)),'energy_J':energy}
    def split(key):
        s=model.sensor(key)
        v=data[:,int(s.adr[0]):int(s.adr[0])+int(s.dim[0])]
        if v.shape[1]==1:df[key]=v[:,0]
        else:
            for j,c in enumerate('wxyz' if v.shape[1]==4 else 'xyz'):df[key+'_'+c]=v[:,j]
        return v
    p=split('centre_m');tip=split('tip_m');quat=split('attitude_wxyz')
    r=Rotation.from_quat(quat[:,[1,2,3,0]]).as_matrix()
    v=split('velocity_mps');split('tag_m');acc=split('specific_force');gyro=split('angular_rate');pivot_force=split('pivot_force')
    angles=np.hstack([split(name+'_rad') for name in ('yaw','pitch','roll')])
    np.testing.assert_allclose(p+r@LEVER,tip,rtol=0,atol=1e-10)
    np.testing.assert_allclose(mv(r,pivot_force)+G,0.,rtol=0,atol=1e-9)
    resid=np.gradient(v,.001,axis=0,edge_order=2)-(mv(r,acc)+G)
    maxinc=float(np.diff(energy).max())
    assert maxinc<1e-8
    assert np.all(np.ptp(angles,axis=0)>.5)
    assert np.max(norm(resid[1:-1]))<.001
    d=dict(engine=mj.__version__,count=len(data),duration_s=10,dt_s=.001,dofs=model.nv,sensors=model.nsensor,
        ranges_rad=np.ptp(angles,axis=0),max_speed_mps=norm(v).max(),max_omega_radps=norm(gyro).max(),
        initial_minus_final_energy_J=energy[0]-energy[-1],max_energy_gain_step_J=maxinc,
        max_tip_mm=norm(tip-CENTRE).max()*1000,acc_residual_mps2=norm(resid[1:-1]).max())
    print(d)
    pd.DataFrame(df).to_csv(out/'cradle.csv',index=False,float_format='%.12g')
    dump(out/'cradle.json',d)
    return p[::10],r[::10]

def fit(p,r):
    # Project the fixed point out by centering before estimating the local lever.
    A=(r-r.mean(0)).reshape(-1,3)
    b=(p.mean(0)-p).ravel()
    lever,_,rank,s=np.linalg.lstsq(A,b,rcond=1e-9)
    return lever,p.mean(0)+r.mean(0)@lever,rank,s

def calibrate(p,r):
    out=folder('calibration')
    # Yaw-only fixture supplies real simulated angular samples for a degenerate control.
    d=pd.read_csv(RUN/'mujoco/pivot.csv').iloc[::10]
    R=Rotation.from_quat(d[['attitude_wxyz_'+c for c in 'xyzw']].to_numpy()).as_matrix()
    yaw=CENTRE-R@LEVER
    assert fit(yaw,R)[2]==2
    full=fit(p,r)
    np.testing.assert_allclose(full[0],LEVER,atol=1e-12,rtol=0)
    assert full[2]==3
    records=[];stored={}
    # A third case compresses the same rotations to 4% amplitude.
    weak=Rotation.from_rotvec(.04*Rotation.from_matrix(r).as_rotvec()).as_matrix()
    cases=[('yaw',yaw,R),('narrow',CENTRE-weak@LEVER,weak),('cradle',p,r)]
    for key,P,Q in cases:
        fit0=fit(P,Q)
        print(key,'rank, singular values',fit0[2],fit0[3])
        fitted=400
        geodesic=Rotation.from_matrix(Q)
        # All conditions use matching first 400 sensor perturbations.
        for trial,child in enumerate(np.random.SeedSequence(SEED).spawn(96)):
            rng=np.random.default_rng(child)
            eps=rng.standard_normal((fitted,6))
            pose=P[:fitted]+.0004*eps[:,:3]
            orient=Q[:fitted]@Rotation.from_rotvec(np.deg2rad(.08)*eps[:,3:]).as_matrix()
            lever,centre,rank,s=fit(pose,orient)
            in_res=norm(pose+orient@lever-centre)
            # Evaluate on independent true orientations of the actual 3-axis fixture, t >= 4.
            test=norm(p[400:]+r[400:]@lever-centre)
            records.append([key,trial,fit0[2],rank,s[0]/s[-1],*lever,*centre,
                norm(lever-LEVER)*1000,norm(centre-CENTRE)*1000,np.sqrt(np.mean(in_res**2))*1000,
                np.percentile(test,95)*1000,test.max()*1000])
            if trial==0:
                stored[key+'_position_m']=pose;stored[key+'_R']=orient
    np.savez_compressed(out/'pivot.npz',**stored,test_p_m=p[400:],test_R=r[400:],true_lever_m=LEVER,true_centre_m=CENTRE)
    a=pd.DataFrame(records,columns='case draw exact_rank noisy_rank condition rx ry rz cx cy cz lever_mm centre_mm residual_mm held_p95_mm held_max_mm'.split())
    a.to_csv(out/'pivot-trials.csv',index=False)
    tab=a.groupby('case').agg(exact_rank=('exact_rank','min'),noisy_rank=('noisy_rank','min'),cond_med=('condition','median'),
        lever_med=('lever_mm','median'),lever_p95=('lever_mm',lambda x:x.quantile(.95)),fit_med=('residual_mm','median'),
        test_med=('held_p95_mm','median'),worst=('held_max_mm','max'))
    tab.to_csv(out/'pivot-summary.csv');print(tab.round(5).to_string())
    dump(out/'pivot.json',dict(seed=SEED,trials=96,training=400,testing=601,sample_s=.01,
        sig_p_m=.0004,sig_rotation_deg=.08,reference_lever_m=LEVER,centre_m=CENTRE,
        note='Unweighted pivot least squares, both position and orientation noisy. Solve even when physical rank is deficient, solely to expose the failure. Yaw poses and compressed controls are synthetic.'))
if __name__=='__main__':calibrate(*simulate())
