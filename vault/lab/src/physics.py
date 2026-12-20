"""Two dynamic MJCF fixtures. No body poses are teleported during a trial."""
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
import mujoco as mj
from common import folder,NODES,TIP,TAG,G,norm,mv,tr,dump,hit
from geometry import occulted

def vec(v):return ' '.join(f'{x:.10g}' for x in v)

def scene(which):
    pivot=which=='pivot'
    assert pivot or which=='rail'
    # A uniform 360 x 40 mm cylinder of mass 220 g, axis Y.
    mass=.22; r=.020; length=.36
    iy=mass*r**2/2
    ix=mass*(3*r*r+length*length)/12
    K=.11 if pivot else .046
    drag=.0012 if pivot else .00055
    spring=.235 if pivot else -.12
    anchor='0 .18 0' if pivot else '0 0 0'
    extent=1.02 if pivot else 3.15
    rail='' if pivot else '''
    <geom name="rail" type="box" pos="5.02 5 1.307" size="1.02 .042 .018" material="nickel"/>
    <geom name="bracket_left" type="box" pos="4.05 5 .65" size=".036 .036 .65" material="graphite"/>
    <geom name="bracket_right" type="box" pos="5.99 5 .65" size=".036 .036 .65" material="graphite"/>
    <body name="carriage" pos="4.35 5 1.5">
      <inertial pos="0 0 -.10" mass=".28" diaginertia=".001 .001 .001"/>
      <joint name="slide" type="slide" axis="1 0 0" stiffness="2.0" springref=".65" damping=".025"/>
      <geom type="box" pos="0 0 -.154" size=".075 .06 .021" material="cobalt"/>
      <geom type="cylinder" pos="0 0 -.080" size=".017 .063" material="nickel"/>
    '''
    support='' if not pivot else '''
    <geom name="pivot_shaft" type="cylinder" pos="5 5.18 1.318" size=".010 .164" material="nickel"/>
    <geom name="base" type="cylinder" pos="5 5.18 1.139" size=".157 .018" material="graphite"/>
    <geom name="socket" type="cylinder" pos="5 5.18 1.475" size=".018 .011" material="gold"/>
    <geom name="table" type="box" pos="5 5 1.08" size=".51 .48 .04" material="slate"/>'''
    sensor_mounts=[]
    for j,xyz in enumerate(NODES,1):
        sensor_mounts.append(f'<site name="N{j}" pos="{vec(xyz)}" size=".028" rgba=".55 .33 .88 1"/>')
        sensor_mounts.append(f'<geom name="mount_{j}" pos="{vec(xyz+[0,0,.048])}" type="box" size=".044 .036 .024" material="cobalt"/>')
    # True extent of the controller. Axial/azimuthal marker positions follow web/layout.mjs.
    leds=[]
    for j,(u,deg) in enumerate([(9,20),(31,149),(56,276),(87,87),(18,217),(38,345),(67,61),(78,205)],1):
        a=np.deg2rad(deg)
        point=[.021*np.cos(a),-.18+.0036*u,.021*np.sin(a)]
        leds.append(f'<site name="led{j}" pos="{vec(point)}" size=".0048" rgba=".26 .83 1 1"/>')
    ticks=[]
    if pivot:
        for theta in np.arange(-5,36,2):
            u=np.deg2rad(theta)
            a=[5+.332*np.sin(u),5.18-.332*np.cos(u),1.122]
            b=[5+.353*np.sin(u),5.18-.353*np.cos(u),1.122]
            ticks.append(f'<geom type="capsule" fromto="{vec(a)} {vec(b)}" size=".0015" material="gold"/>')
    else:
        for x in np.arange(4.1,5.95,.1):
            ticks.append(f'<geom pos="{x:.2f} 4.956 1.307" type="box" size=".002 .002 .014" material="gold"/>')
    return f'''<mujoco model="Object Tracking • {'Fixed tip' if pivot else 'Moving carriage'}">
  <compiler angle="radian" inertiafromgeom="false"/>
  <option timestep=".001" integrator="RK4" gravity="0 0 -9.80665"/>
  <statistic center="5 5 1.46" extent="{extent}"/>
  <visual>
    <global azimuth="126" elevation="-30" offwidth="1280" offheight="720"/>
    <map znear=".005" zfar="50"/>
    <quality shadowsize="2048"/>
    <headlight ambient=".45 .45 .45" diffuse=".62 .62 .62" specular=".35 .35 .35"/>
  </visual>
  <asset>
    <texture name="grid" type="2d" builtin="checker" width="512" height="512" rgb1=".14 .18 .20" rgb2=".175 .22 .24" mark="edge" markrgb=".28 .33 .36"/>
    <material name="floor" texture="grid" texrepeat="5 5" reflectance=".07"/>
    <material name="graphite" rgba=".09 .14 .19 1" shininess=".45" specular=".6"/>
    <material name="slate" rgba=".22 .3 .34 1"/>
    <material name="nickel" rgba=".59 .68 .74 1" specular=".9"/>
    <material name="cobalt" rgba=".11 .46 .79 1"/>
    <material name="gold" rgba="1 .64 .13 1"/>
    <material name="radio" rgba=".55 .35 .88 1"/>
    <material name="jade" rgba=".18 .70 .41 1"/>
  </asset>
  <default><geom contype="0" conaffinity="0"/><site size=".004"/></default>
  <worldbody>
    <light pos="4 4 3" dir=".3 .35 -1" diffuse=".72 .72 .72"/>
    <geom name="floor_plane" type="plane" size="5 5 .1" pos="5 5 0" material="floor"/>
    <geom name="wall" type="box" pos="5 10.025 1.5" size="5 .025 1.5" material="slate"/>
    <geom name="screen" type="box" pos="5 3.4 1.2" size="3 .035 1.2" rgba=".24 .34 .46 .16"/>
    {' '.join(sensor_mounts)}
    {' '.join(ticks)}
    {support}
    {rail}
    <body name="wand" pos="{'5 5 1.5' if pivot else '0 0 0'}">
      <inertial pos="0 0 0" mass="{mass}" diaginertia="{ix:.12g} {iy:.12g} {ix:.12g}"/>
      <joint name="yaw" type="hinge" axis="0 0 1" pos="{anchor}" stiffness="{K}" damping="{drag}" springref="{spring}"/>
      <geom name="core" type="cylinder" fromto="0 -.18 0 0 .18 0" size=".020" material="graphite"/>
      <geom name="handle" type="cylinder" fromto="0 -.166 0 0 -.105 0" size=".0204" material="nickel"/>
      <geom name="tag_band" type="cylinder" fromto="0 -.088 0 0 -.072 0" size=".0207" material="radio"/>
      <geom name="imu_band" type="cylinder" fromto="0 -.012 0 0 .012 0" size=".0209" material="gold"/>
      <geom name="receiver" type="box" pos="0 .041 .025" size=".018 .021 .007" material="jade"/>
      <geom name="emitter" type="cylinder" fromto="0 .119 0 0 .155 0" size=".0208" material="cobalt"/>
      <geom name="cap" type="cylinder" fromto="0 .17 0 0 .180 0" size=".0207" material="gold"/>
      <site name="imu" pos="0 0 0" rgba="1 .72 .2 1"/>
      <site name="tip" pos="0 .18 0" rgba="1 .70 .12 1" size=".006"/>
      <site name="beam" pos="0 .18 0" zaxis="0 1 0" rgba="1 .70 .12 1"/>
      <site name="tag" pos="0 -.08 0" rgba=".63 .33 .9 1"/>
      {' '.join(leds)}
    </body>
    {'' if pivot else '</body>'}
  </worldbody>
  <sensor>
    <accelerometer name="specific_force" site="imu"/>
    <gyro name="angular_rate" site="imu"/>
    <accelerometer name="tip_force" site="tip"/>
    <framepos name="centre_m" objtype="site" objname="imu"/>
    <framelinvel name="velocity_mps" objtype="site" objname="imu"/>
    <framepos name="tip_m" objtype="site" objname="tip"/>
    <framepos name="tag_m" objtype="site" objname="tag"/>
    <framequat name="attitude_wxyz" objtype="site" objname="imu"/>
    <rangefinder name="wall_range_m" site="beam"/>
    <jointpos name="yaw_rad" joint="yaw"/>
    <jointvel name="spin_radps" joint="yaw"/>
  </sensor>
</mujoco>'''

def sample(which,seconds=6):
    out=folder('mujoco')
    path=out/(which+'.xml')
    path.write_text(scene(which)+'\n')
    model=mj.MjModel.from_xml_path(str(path))
    d=mj.MjData(model)
    h=model.opt.timestep
    ticks=round(seconds/h)+1
    log=np.zeros((ticks,model.nsensordata))
    joints=np.zeros((ticks,model.nq))
    lights=np.zeros((ticks,8,3))
    sites=[model.site(f'led{k}').id for k in range(1,9)]
    for i in range(ticks):
        mj.mj_forward(model,d)
        log[i]=d.sensordata
        joints[i]=d.qpos
        lights[i]=d.site_xpos[sites]
        if i<ticks-1:mj.mj_step(model,d)
    np.testing.assert_allclose(d.time,seconds,rtol=0,atol=1e-9)
    data={'time_s':np.arange(ticks)*h}
    def field(key):
        item=model.sensor(key)
        a=int(item.adr[0]); width=int(item.dim[0])
        v=log[:,a:a+width]
        if width==1:data[key]=v[:,0]
        else:
            for j,c in enumerate('xyzw'[:3] if width==3 else 'wxyz'):data[key+'_'+c]=v[:,j]
        return v
    p=field('centre_m'); v=field('velocity_mps')
    tip=field('tip_m'); tag=field('tag_m')
    gyro=field('angular_rate'); accel=field('specific_force')
    tip_a=field('tip_force')
    wxyz=field('attitude_wxyz')
    r=Rotation.from_quat(wxyz[:,[1,2,3,0]]).as_matrix()
    distance=field('wall_range_m')[:,0]
    theta=field('yaw_rad')[:,0]
    spin=field('spin_radps')[:,0]
    numerical_acc=np.gradient(v,h,axis=0,edge_order=2)
    estimate=mv(r,accel)+G
    wall=hit(tip,r[:,:,1])
    d_ray=norm(wall-tip[:,[0,2]])**2+(10-tip[:,1])**2
    data['wall_x_m'],data['wall_z_m']=wall.T
    data['acc_residual_mps2']=norm(numerical_acc-estimate)
    assert np.all(distance>0)
    assert np.isfinite(wall).all()
    np.testing.assert_allclose(tip,p+r@TIP,atol=1e-10,rtol=0)
    np.testing.assert_allclose(tag,p+r@TAG,atol=1e-10,rtol=0)
    np.testing.assert_allclose(gyro[:,2],spin,atol=1e-11,rtol=0)
    np.testing.assert_allclose(distance,np.sqrt(d_ray),atol=1e-8,rtol=0)
    np.testing.assert_allclose(numerical_acc,estimate,atol=1e-5,rtol=0)
    np.testing.assert_allclose(np.gradient(theta,h,edge_order=2),spin,atol=1e-5,rtol=0)
    if which=='pivot':
        np.testing.assert_allclose(tip,np.broadcast_to([5.,5.18,1.5],tip.shape),atol=1e-12)
        np.testing.assert_allclose(mv(r,tip_a)+G,0,atol=1e-10)
    df=pd.DataFrame(data)
    df.to_csv(out/(which+'.csv'),index=False,float_format='%.11g')
    # Offline geometric observations, kept distinct from the MuJoCo sensor table.
    distance_tag=norm(tag[:,None]-NODES)
    los=~occulted(lights[::10,:,None,:],NODES)
    np.savez_compressed(out/(which+'-optics.npz'),time_s=data['time_s'][::10],
        leds_m=lights[::10],visible=los,ideal_range_m=distance_tag[::10],nodes_m=NODES)
    res=dict(engine=mj.__version__,scene=which,sensor_count=model.nsensor,dofs=model.nv,
        dt_s=h,samples=ticks,min_z_m=tip[:,2].min(),travel_m=norm(np.diff(p,axis=0)).sum(),
        max_centre_speed_mps=norm(v).max(),tip_from_initial_mm=1000*norm(tip-tip[0]).max(),
        gyro_peak_radps=norm(gyro).max(),max_force_residual_mps2=data['acc_residual_mps2'].max(),
        gravity_removed_tip_peak_mps2=norm(mv(r,tip_a)+G).max(),wall_range_residual_m=abs(distance-np.sqrt(d_ray)).max(),
        wall_excursion_x_m=np.ptp(wall[:,0]),visible_min=int(los.sum(-1).min()),visible_max=int(los.sum(-1).max()))
    print(res)
    return res
if __name__=='__main__':
    records=[sample(which) for which in ['pivot','rail']]
    dump(folder('mujoco')/'checks.json',records)
