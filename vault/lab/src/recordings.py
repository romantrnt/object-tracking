"""Native Rerun timelines of the three experiments. No server is needed to log recordings."""
import subprocess as sp
import uuid
import numpy as np
import pandas as pd
import rerun as rr
import rerun.blueprint as bp
from common import RUN,LAB,NODES,folder,TIP,hit,dump

BLUE=[94,186,244]; GREEN=[152,208,122]; GOLD=[247,196,89]; PURPLE=[199,156,255]
RED=[255,122,102]; WHITE=[230,233,238]; GREY=[120,141,158]; AQUA=[65,211,195]

def vecs(f,n):
    return f[[n+'_'+c for c in 'xyz']].to_numpy()
def wall(f,n):
    return np.column_stack([f[n+'_u'],np.full(len(f),10.),f[n+'_v']])
def design(title,charts,local=False):
    scene=bp.Spatial3DView(origin='/world',name=title,background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),
        eye_controls=bp.EyeControls3D(position=[5.55,4.23,2.28] if local else [11.8,-7.5,10.7],
        look_target=[5,5.04,1.49] if local else [5,5,1.4],eye_up=[0,0,1]))
    plots=[bp.TimeSeriesView(origin='/'+name,name=caption) for name,caption in charts]
    return bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*plots),column_shares=[1.08,1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=.5),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)

def begin(name,blueprint):
    path=folder('rerun')/(name+'.rrd')
    rec=rr.RecordingStream('Object Tracking - '+name,recording_id=uuid.uuid5(uuid.NAMESPACE_URL,'ot-rd/'+name+'/'+RUN.name))
    rec.save(path,default_blueprint=blueprint)
    rec.log('world',rr.ViewCoordinates.RFU,static=True)
    return rec,path

def finish(rec,path):
    rec.flush()
    rec.disconnect()
    capture=sp.run(['rerun','rrd','verify',str(path)],text=True,capture_output=True)
    path.with_suffix('.verify.txt').write_text(capture.stdout+capture.stderr)
    capture.check_returncode()
    print(path.name,path.stat().st_size,'bytes',flush=True)

def plot(rec,key,values,t,c,label,markers=False):
    if markers:
        rec.log(key,rr.SeriesPoints(colors=[c],marker_sizes=[4],names=[label]),static=True)
    else:
        rec.log(key,rr.SeriesLines(colors=[c],widths=[1.65],names=[label]),static=True)
    rec.send_columns(key,indexes=[rr.TimeColumn('motion',duration=np.asarray(t,dtype=float))],columns=rr.Scalars.columns(scalars=np.array(values,dtype=float)))

def line(rec,key,points,c,width=.012):
    rec.log('world/'+key.replace(' ','_'),rr.LineStrips3D([points],colors=[c],radii=[width]),static=True)

def room(rec):
    frame=[[0,0,0],[10,0,0],[10,10,0],[0,10,0],[0,0,0]]
    line(rec,'ground',frame,GREY)
    line(rec,'wall',[[0,10,0],[10,10,0],[10,10,3],[0,10,3],[0,10,0]],WHITE)
    grid=[[[i,0,0],[i,10,0]] for i in range(1,10)]+[[[0,i,0],[10,i,0]] for i in range(1,10)]
    rec.log('world/grid',rr.LineStrips3D(grid,colors=[[53,73,91]],radii=[.006]),static=True)
    rec.log('world/mounts',rr.Points3D(NODES,colors=[BLUE]*4+[PURPLE]*4+[GREEN],radii=.067,labels=[f'N{j+1}' for j in range(9)],show_labels=True),static=True)
    rec.log('world/surface',rr.Points3D([[5,10,3.24]],colors=[GOLD],labels=['Y = 10 m'],show_labels=True,radii=.02),static=True)

def dynamic(rec,t,traces,step,rod=None,rod_c=GOLD,width=.05):
    for j in sorted(set(range(0,len(t),step))|{len(t)-1}):
        rec.set_time('motion',duration=float(t[j]))
        for name,p,c in traces:
            rec.log('world/'+name.replace(' ','_'),rr.Points3D([p[j]],colors=[c],radii=width))
        if rod is not None:
            a,b=rod
            rec.log('world/ray',rr.LineStrips3D([[a[j],b[j]]],colors=[rod_c],radii=[.009]))
def chain():
    rec,path=begin('four-streams',design('The working tip and its projection   /   metres',[
        ('errors','Tip error   /   mm   ·   draw 0'),('display','Wall at +30 ms   /   mm'),('received','Packet deliveries   /   channel')]))
    room(rec)
    raw=np.load(RUN/'raw/chain_truth.npz')
    p=raw['p'][1:421]; r=raw['r'][1:421]
    tip=p+r@TIP
    uv=hit(tip,r[...,1])
    target=np.column_stack([uv[:,0],np.full(420,10.),uv[:,1]])
    line(rec,'reference',tip,BLUE,.018);line(rec,'wall path',target,GOLD,.018)
    f=pd.read_csv(RUN/'chain/ranges.csv'); t=f.time_ms.to_numpy()/1000
    bad=pd.read_csv(RUN/'chain/biased.csv')
    traces=[('tip',tip,BLUE),('wall point',target,GOLD),('estimate',vecs(f,'tip_m'),AQUA),('biased tip',vecs(bad,'tip_m'),RED)]
    line(rec,'biased path',vecs(bad,'tip_m'),RED,.011)
    for mode,c,label in [('ranges',AQUA,'Clean'),('inertial',WHITE,'IMU'),('biased',RED,'Biased'),('gate',PURPLE,'Gated')]:
        table=pd.read_csv(RUN/f'chain/{mode}.csv')
        plot(rec,'errors/'+mode,table.tip_mm,t,c,label)
    plot(rec,'errors/limit',np.full(len(t),20.),t,GOLD,'20 mm')
    plot(rec,'display/held',f.hold30_mm,t,GREY,'Hold')
    plot(rec,'display/prediction',f.predict30_mm,t,AQUA,'Forecast')
    plot(rec,'display/biased',bad.predict30_mm,t,RED,'Biased forecast')
    for bit,color,label in [(1,BLUE,'IR'),(2,GREEN,'Lighthouse'),(4,PURPLE,'UWB')]:
        when=(f.fresh.to_numpy().astype(int)&bit)!=0
        plot(rec,'received/'+label,np.full(when.sum(),bit),t[when],color,label,True)
    dynamic(rec,t,traces,1,(tip,target))
    finish(rec,path)

def blackout():
    rec,path=begin('fixed-gain',design('The 4–6 s blackout   /   metres',[
        ('errors','Tip error   /   mm'),('wall','Wall error   /   mm'),('age','Optical age   /   ms')]))
    room(rec)
    raw=np.load(RUN/'timing/fixed_gain.npz')
    t=raw['time_ms']/1000
    p=raw['truth'][:,:3]; target=raw['true_wall']; spot=np.column_stack([target[:,0],np.full(len(p),10.),target[:,1]])
    q=raw['estimate'][:,3,:3]
    line(rec,'truth path',p,BLUE,.017)
    line(rec,'target path',spot,GOLD,.018)
    gap=(t>=4)&(t<6.01)
    line(rec,'estimated during loss',q[gap],RED,.021)
    line(rec,'no UWB',raw['estimate'][gap,7,:3],GREY,.02)
    for group in ('errors','wall'):
        for m,c,name in [(3,PURPLE,'With radio'),(7,RED,'IMU only')]:
            plot(rec,group+'/mask'+str(m),raw['tip_mm' if group=='errors' else 'wall_mm'][:,m],t,c,name)
    plot(rec,'errors/limit',np.full(len(t),20.),t,GOLD,'20 mm')
    plot(rec,'age/optics',raw['age_ms'][:,3],t,BLUE,'Age')
    plot(rec,'age/limit',np.full(len(t),80.),t,RED,'Limit')
    dynamic(rec,t,[('truth',p,BLUE),('estimate',q,PURPLE),('wall hit',spot,GOLD)],5,(p,spot))
    finish(rec,path)

def pivot():
    rec,path=begin('pivot',design('Fixed tip   /   360 mm controller',[
        ('accel','Specific force in body axes   /   m/s²'),('omega','Angular velocity about Z   /   rad/s'),('surface','X on the wall   /   m')],True))
    f=pd.read_csv(RUN/'mujoco/pivot.csv')
    t=f.time_s.to_numpy()
    p=vecs(f,'centre_m'); tip=vecs(f,'tip_m'); tag=vecs(f,'tag_m')
    tail=2*p-tip
    line(rec,'hinge',[[5,5.18,1.17],[5,5.18,1.5]],GREY,.009)
    line(rec,'centre path',p[::25],BLUE,.002)
    line(rec,'tail path',tail[::25],GREY,.002)
    rec.log('world/working_tip',rr.Points3D([tip[0]],radii=.024,colors=[GOLD],labels=['Fixed tip'],show_labels=True),static=True)
    led=np.load(RUN/'mujoco/pivot-optics.npz')['leds_m']
    for k in range(0,len(t),10):
        rec.set_time('motion',duration=float(t[k]))
        rec.log('world/controller',rr.LineStrips3D([[tail[k],tip[k]]],colors=[[128,145,161]],radii=[.018]))
        rec.log('world/IMU',rr.Points3D([p[k]],colors=[GOLD],radii=.022,labels=['IMU'],show_labels=True))
        rec.log('world/tag',rr.Points3D([tag[k]],colors=[PURPLE],radii=.022,labels=['UWB'],show_labels=True))
        rec.log('world/LEDs',rr.Points3D(led[k//10],colors=[BLUE],radii=.005))
    for key,c,name in [('specific_force_x',BLUE,'Centre X'),('specific_force_y',GREEN,'Centre Y'),('tip_force_x',GOLD,'Tip X')]:
        plot(rec,'accel/'+key,f[key],t,c,name)
    plot(rec,'omega/gyro',f.angular_rate_z,t,PURPLE,'Gyro Z')
    plot(rec,'surface/x',f.wall_x_m,t,GOLD,'Wall X')
    finish(rec,path)

if __name__=='__main__':
    rr.set_strict_mode(True)
    for func in [chain,blackout,pivot]:func()
