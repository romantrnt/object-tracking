"""Exact ambiguity of a rigid body with one tag. Local units SI. +Z is up.
Two independent checks: closed-form continuous motion and a passive MuJoCo carriage.
"""
import numpy as np,pandas as pd
import mujoco as mj
from scipy.spatial.transform import Rotation
from common import *
def histories(t,rate_dps=.5,lever=TAG):
    # The sign indexes two possible worlds, never two simultaneously fused bodies.
    t=np.atleast_1d(np.asarray(t,dtype=float))
    s=np.stack([4.5+.5*t,np.full_like(t,5.),np.full_like(t,1.5)],-1)
    w=np.array([-1.,1.])[:,None]*np.deg2rad(rate_dps)
    r=Rotation.from_euler('z',(w*t[None]).reshape(-1,1)).as_matrix().reshape(2,len(t),3,3)
    axis=np.array([0.,1.,0.])
    omega=np.broadcast_to(w[...,None]*[0,0,1],(2,len(t),3))
    p=s-r@lever
    v=np.array([.5,0,0])-mv(r,np.cross(omega,lever))
    a=-mv(r,np.cross(omega,np.cross(omega,lever)))
    tag=p+r@lever
    tip=p+r@TIP
    ray=r@axis
    wall=hit(tip,ray)
    ranges=norm(tag[:,:,None,:]-NODES)
    b=-omega
    return dict(t_s=t,R=r,center_m=p,v_mps=v,accel_mps2=a,tip_m=tip,tag_m=tag,
        ranges_m=ranges,ray=ray,wall_xz_m=wall,specific_force=mv(tr(r),a-G),
        true_gyro=omega,gyro_bias=b,reported_gyro=omega+b)
def fixture():
    marks=[]
    for k in range(41):
        x=4.4+.03*k
        marks.append(f'<geom type="box" pos="{x} 4.915 1.345" size=".0011 {.021 if k%5==0 else .009} .0006" material="gold"/>')
    for x in [4.29,5.71]:
        marks.append(f'<geom type="box" pos="{x} 5 1.22" size=".052 .12 .096" material="base"/>')
        marks.append(f'<geom type="box" pos="{x} 5 1.355" size=".034 .094 .043" material="steel"/>')
    return f'''<mujoco model="Object Tracking • One range tag, two turns">
  <compiler angle="radian" inertiafromgeom="true"/>
  <option timestep=".001" integrator="RK4" gravity="0 0 -9.80665"/>
  <statistic center="5 5.04 1.405" extent="1.92"/>
  <visual>
    <global azimuth="122" elevation="-37" offwidth="1280" offheight="800"/>
    <quality shadowsize="2048"/>
    <map znear=".004" zfar="42"/>
    <headlight ambient=".5 .5 .5" diffuse=".65 .65 .65" specular=".5 .5 .5"/>
  </visual>
  <asset>
    <texture name="grid" type="2d" builtin="checker" width="512" height="512" rgb1=".127 .156 .19" rgb2=".145 .175 .211" mark="edge" markrgb=".26 .28 .31"/>
    <material name="deck" texture="grid" texrepeat="14 14"/>
    <material name="base" rgba=".055 .076 .094 1"/>
    <material name="black" rgba=".039 .047 .055 1"/>
    <material name="steel" rgba=".52 .58 .64 1" specular=".75"/>
    <material name="white" rgba=".905 .92 .88 1"/>
    <material name="violet" rgba=".59 .405 .85 1"/>
    <material name="blue" rgba=".095 .44 .76 1"/>
    <material name="gold" rgba=".95 .61 .17 1" specular=".67"/>
    <material name="green" rgba=".2 .69 .41 1"/>
  </asset>
  <default><geom contype="0" conaffinity="0"/></default>
  <worldbody>
    <light pos="4 3.9 4" dir=".18 .28 -1" diffuse=".84 .84 .83"/>
    <geom type="box" pos="5 10.015 1.5" size="5 .015 1.5" material="white"/>
    <geom type="plane" pos="5 5 1.12" size="1.48 .95 .1" material="deck"/>
    <geom type="box" pos="5 5 1.311" size=".75 .12 .033" material="base"/>
    <geom type="cylinder" fromto="4.28 4.95 1.372 5.72 4.95 1.372" size=".011" material="steel"/>
    <geom type="cylinder" fromto="4.28 5.05 1.372 5.72 5.05 1.372" size=".011" material="steel"/>
    {''.join(marks)}
    <body name="slide" pos="4.5 5 1.5">
      <joint name="rail" type="slide" axis="1 0 0"/>
      <geom type="box" pos="0 0 -.115" size=".058 .081 .023" material="blue" mass=".20"/>
      <geom type="cylinder" pos="0 0 -.064" size=".027 .028" material="steel" mass=".045"/>
      <geom type="cylinder" pos="0 0 -.034" size=".046 .008" material="base" mass=".024"/>
      <body name="wand">
        <joint name="turn" type="hinge" axis="0 0 1"/>
        <geom name="rod" type="cylinder" fromto="0 -.10 0 0 .26 0" size=".015" mass=".150" material="white"/>
        <geom name="balance" type="cylinder" fromto="0 -.1225 0 0 -.0775 0" size=".022" mass=".120" material="steel"/>
        <geom type="cylinder" fromto="0 -.014 0 0 .014 0" size=".024" mass="0" material="violet"/>
        <geom type="cylinder" fromto="0 .07 0 0 .09 0" size=".016" mass="0" material="gold"/>
        <geom type="cylinder" fromto="0 .235 0 0 .259 0" size=".016" mass="0" material="green"/>
        <site name="tag" pos="0 0 0" size=".004" rgba=".78 .46 .96 1"/>
        <site name="imu" pos="0 .08 0" size=".002" rgba=".92 .71 .15 1"/>
        <site name="tip" pos="0 .26 0" size=".002" zaxis="0 1 0" rgba=".11 .36 .65 1"/>
      </body>
    </body>
  </worldbody>
  <sensor>
    <accelerometer name="specific_force" site="imu"/>
    <gyro name="true_gyro" site="imu"/>
    <framepos name="tag_m" objtype="site" objname="tag"/>
    <framepos name="center_m" objtype="site" objname="imu"/>
    <framepos name="tip_m" objtype="site" objname="tip"/>
    <framezaxis name="ray" objtype="site" objname="tip"/>
    <rangefinder name="wall_range" site="tip"/>
  </sensor>
  <keyframe>
    <key name="left" qvel=".5 {np.deg2rad(.5)}"/>
    <key name="right" qvel=".5 {-np.deg2rad(.5)}"/>
  </keyframe>
</mujoco>'''
def compare(xml,t,h):
    m=mj.MjModel.from_xml_path(str(xml))
    assert np.max(np.abs(m.body('wand').ipos))<1e-12
    d=mj.MjData(m)
    parts=[]
    for name in ['right','left']:
        mj.mj_resetDataKeyframe(m,d,m.key(name).id)
        history=[]
        for i,ts in enumerate(t):
            mj.mj_forward(m,d)
            assert abs(d.time-ts)<1e-10
            history.append(d.sensordata.copy())
            if i+1<len(t):mj.mj_step(m,d)
        parts.append(np.stack(history))
    v=np.stack(parts)
    probe={m.sensor(i).name:v[:,:,j:j+k] for i,(j,k) in enumerate(zip(m.sensor_adr,m.sensor_dim))}
    assert (probe['wall_range']>0).all()
    probe['wall_xz_m']=(probe['tip_m']+probe['wall_range']*probe['ray'])[...,[0,2]]
    probe['ranges_m']=norm(probe['tag_m'][:,:,None]-NODES)
    probe['reported_gyro']=probe['true_gyro']+h['gyro_bias']
    errors={k:np.max(np.abs(v-h[k])) for k,v in probe.items() if k in h}
    assert max(errors.values())<1e-9,errors
    return errors,probe
def run():
    dest=folder('ambiguity')
    scene=folder('mujoco')/'balance.xml'
    scene.write_text(fixture())
    t=np.arange(2001)/1000
    h=histories(t)
    errors,probe=compare(scene,t,h)
    np.savez_compressed(dest/'continuous.npz',**h)
    np.savez_compressed(dest/'mechanical.npz',t_s=t,**probe)
    maxdiff=lambda k:float(np.max(np.abs(h[k][0]-h[k][1])))
    equal={k:maxdiff(k) for k in ['specific_force','reported_gyro','ranges_m']}
    assert max(equal.values())<1e-13 and np.isfinite(h['wall_xz_m']).all()
    series=pd.DataFrame(dict(t_s=t,tag_x_m=h['tag_m'][0,:,0]))
    for k in ['center_m','tip_m','wall_xz_m']:
        series[k+'_left']=h[k][1,:,0]
        series[k+'_right']=h[k][0,:,0]
        series[k+'_half_mm']=norm(h[k][0]-h[k][1])*500
    series.to_csv(dest/'paths.csv',index=False)
    scan=[]
    for rate in [.05,.1,.2,.25,.5,1.,2.,3.,5.]:
        for sec in [.25,.5,1.,2.,3.,4.]:
            for lever in [TAG,np.zeros(3)]:
                q=histories(np.array([0.,sec]),rate,lever)
                assert np.isfinite(q['wall_xz_m']).all()
                row=dict(rate_deg_s=rate,t_s=sec,tag_y_m=lever[1],initial_v_gap_mm_s=norm(q['v_mps'][0,0]-q['v_mps'][1,0])*1000)
                for label,k in [('center','center_m'),('tip','tip_m'),('wall','wall_xz_m')]:
                    row[label+'_bound_mm']=norm(q[k][0,-1]-q[k][1,-1])*500
                assert abs(row['wall_bound_mm']-5000*np.tan(np.deg2rad(rate*sec)))<1e-8
                scan.append(row)
    pd.DataFrame(scan).to_csv(dest/'bounds.csv',index=False)
    doc=dict(assumptions='Rotating about one tag on a constant-speed horizontal carriage. Two opposite constant gyro biases. No raw optical updates.',
        rate_deg_s=.5,duration_s=2,tag_m=TAG,tip_m=TIP,interval_s=.001,world_g=G,anchors=NODES,
        biases_rad_s=h['gyro_bias'][:,0],initial_v_mps=h['v_mps'][:,0],measured_specific_force=h['specific_force'][0,0],
        same_data_max_abs_si=equal,mechanics_max_abs_si=errors,endpoint=series.iloc[-1].to_dict())
    dump(dest/'check.json',doc)
    print(doc)
if __name__=='__main__':run()
