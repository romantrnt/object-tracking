"""Native experiments inspecting object anatomy and image-fit failures."""
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,NODES
from recordings import rr,bp,begin,finish,plot,line,vecs,design,BLUE,GOLD,GREEN,PURPLE,RED,AQUA,WHITE,GREY

def cradle():
    rec,path=begin('cradle',design('Pivot calibration   /   three axes',[
        ('motion_rad','Joint angles   /   rad'),('accel','Tracker specific force   /   m/s²'),('rate','Local gyro   /   rad/s')],True))
    d=pd.read_csv(RUN/'mujoco/cradle.csv')
    t=d.time_s.to_numpy()
    for c,col,angle in zip('xyz',[BLUE,GREEN,PURPLE],['yaw','pitch','roll']):
        plot(rec,'motion_rad/'+angle,d[angle+'_rad'],t,col,angle.capitalize())
        plot(rec,'accel/'+c,d['specific_force_'+c],t,col,c.upper())
        plot(rec,'rate/'+c,d['angular_rate_'+c],t,col,c.upper())
    f=d.iloc[::20]
    cen=vecs(f,'centre_m');tip=vecs(f,'tip_m');tag=vecs(f,'tag_m')
    R=Rotation.from_quat(f[['attitude_wxyz_'+x for x in 'xyzw']].to_numpy()).as_matrix()
    A=Rotation.from_rotvec(f.yaw_rad.to_numpy()[:,None]*[0.,0.,1.]).as_matrix()
    B=A@Rotation.from_rotvec(f.pitch_rad.to_numpy()[:,None]*[1.,0.,0.]).as_matrix()
    def circle(i,j,r):
        v=np.zeros((65,3));z=np.linspace(0,2*np.pi,65)
        v[:,i]=r*np.cos(z);v[:,j]=r*np.sin(z)
        return v
    hoops=[circle(0,2,.47),circle(0,1,.43),circle(1,2,.39)]
    line(rec,'stem',[[5,5,.91],[5,5,1.03]],GREY,.027)
    line(rec,'base',circle(0,1,.27)+[5,5,.91],GOLD,.012)
    line(rec,'trajectory',cen[::2],AQUA,.0012)
    for k,ts in enumerate(f.time_s):
        rec.set_time('motion',duration=float(ts))
        ring=[h@q[k].T+tip[k] for h,q in zip(hoops,[A,B,R])]
        rec.log('world/hoops',rr.LineStrips3D(ring,colors=[BLUE,GREEN,PURPLE],radii=[.009,.008,.007]))
        tail=tip[k]-.39*R[k,:,1]
        rec.log('world/body',rr.LineStrips3D([[tail,tip[k]]],colors=[WHITE],radii=.018))
        rec.log('world/sites',rr.Points3D([tip[k],cen[k],tag[k]],colors=[GOLD,RED,PURPLE],radii=[.018,.021,.022]))
        rec.log('world/axes',rr.Arrows3D(origins=np.tile(tip[k],(3,1)),vectors=R[k].T*.12,colors=[RED,GREEN,BLUE],radii=.003))
    finish(rec,path)

def camera():
    rec,path=begin('centroids',design('LED visibility   /   moving carriage',[
        ('spots','Rays used   /   count'),('tip','Working point   /   mm'),('wall','Projected spot   /   mm')]))
    a=np.load(RUN/'camera/centroids.npz')
    d=np.load(RUN/'mujoco/rail-optics.npz')
    t=d['time_s'];p=d['leds_m']
    q=np.load(RUN/'camera/direct-poses.npz')
    active=a['visible']
    plot(rec,'spots/observed',active.sum((1,2)),t,BLUE,'Centroids')
    plot(rec,'spots/points',(active.sum(2)>=2).sum(1),t,GREEN,'Triangulated')
    errors=pd.read_csv(RUN/'camera/direct-frames.csv')
    for key,col,name in [('triangulate',RED,'Triangulate'),('pixels',BLUE,'Image fit')]:
        data=errors[(errors['case']=='screen')&(errors.method==key)]
        for channel in ['tip','wall']:plot(rec,channel+'/'+key,data[channel+'_mm'],t,col,name)
    rec.log('world/screen',rr.Boxes3D(centers=[[5.,3.4,1.2]],half_sizes=[[3.,.035,1.2]],colors=[[185,95,67,80]],fill_mode=rr.components.FillMode.Solid),static=True)
    rec.log('world/nodes',rr.Points3D(NODES,colors=[BLUE if i in [2,3,6,7,8] else GREY for i in range(9)],radii=.085,
        labels=['N'+str(i) for i in range(1,10)],show_labels=True),static=True)
    line(rec,'perimeter',[[0,0,0],[10,0,0],[10,10,0],[0,10,0],[0,0,0]],GREY,.012)
    for j in [0,10]:line(rec,'vertical'+str(j),[[j,10,0],[j,10,3]],GREY,.013)
    line(rec,'wall_top',[[0,10,3],[10,10,3]],GREY,.014)
    for k in range(0,len(t),2):
        rec.set_time('motion',duration=float(t[k]))
        rays=[[NODES[node],p[k,led]] for led,node in zip(*np.where(active[k]))]
        rec.log('world/rays',rr.LineStrips3D(rays,colors=[[72,166,232,150]],radii=.003))
        rec.log('world/markers',rr.Points3D(p[k],colors=[BLUE],radii=.028))
        direction=q['screen_R'][k,:,1]; c=q['screen_p_m'][k]
        rec.log('world/body',rr.LineStrips3D([[c-.18*direction,c+.18*direction]],colors=[GOLD],radii=.034))
        rec.log('world/projection',rr.LineStrips3D([[c+.18*direction,c+(10.-c[1])/direction[1]*direction]],colors=[GOLD],radii=.013))
    finish(rec,path)
if __name__=='__main__':
    rr.set_strict_mode(True)
    import sys
    for f in (cradle,camera):
        if not sys.argv[1:] or f.__name__ in sys.argv[1:]:f()
