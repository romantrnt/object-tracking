"""Synchronized wall impacts, tag motion and incompatible tip positions. Two possible worlds."""
from recordings import *
from common import norm
def main():
    rr.set_strict_mode(True)
    charts=[('angle','True yaw and integrated reported gyro   /   °'),('tip','Tip X relative to tag   /   mm'),('wall','Wall X relative to tag   /   mm')]
    scene=bp.Spatial3DView(origin='/world',name='Top view   /   one tag, two possible rays',background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[5,7.25,9.3],look_target=[5,7.25,1.5],eye_up=[0,1,0]))
    graphs=[bp.TimeSeriesView(origin='/'+name,name=caption) for name,caption in charts]
    blueprint=bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*graphs),column_shares=[.85,1.1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=1.75),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('twins',blueprint)
    d=np.load(RUN/'ambiguity/mechanical.npz')
    t=d['t_s'];tag=d['tag_m'][0];tips=d['tip_m']
    wall=np.stack([d['wall_xz_m'][:,:,0],np.full((2,len(t)),10.),d['wall_xz_m'][:,:,1]],-1)
    line(rec,'wall',[[3.5,10,1.5],[6.5,10,1.5]],WHITE,.016)
    line(rec,'tag_track',tag[[0,-1]],PURPLE,.015)
    for v,label in [(10.29,'Wall   /   Y = 10 m'),(4.5,'Shared tag path   /   Y = 5 m')]:
        rec.log('world/legend'+str(int(v)),rr.Points3D([[5,v,1.5]],colors=[GREY],radii=.004,labels=[label],show_labels=True),static=True)
    for x in np.arange(3.5,6.51,.1):
        a=.13 if abs(2*x-round(2*x))<1e-5 else .055
        line(rec,'tick'+str(round(x*10)),[[x,10,1.5],[x,10+a,1.5]],GREY,.005)
    for j,(label,c) in enumerate([('Right',GOLD),('Left',BLUE)]):
        yaw=np.rad2deg(np.arctan2(-d['ray'][j,:,0],d['ray'][j,:,1]))
        plot(rec,'angle/'+label,yaw,t,c,label)
        plot(rec,'tip/'+label,1000*(tips[j,:,0]-tag[:,0]),t,c,label)
        plot(rec,'wall/'+label,1000*(wall[j,:,0]-tag[:,0]),t,c,label)
    plot(rec,'angle/shared',np.rad2deg(np.cumsum(d['reported_gyro'][0,:,2]))*.001,t,PURPLE,'Reported')
    for k in range(0,len(t),10):
        rec.set_time('motion',duration=float(t[k]))
        rec.log('world/tag',rr.Points3D([tag[k]],colors=[PURPLE],radii=.047))
        rec.log('world/hits',rr.Points3D(wall[:,k],colors=[GOLD,BLUE],radii=.037))
        rec.log('world/tips',rr.Points3D(tips[:,k],colors=[GOLD,BLUE],radii=.026))
        rec.log('world/rays',rr.LineStrips3D([[tag[k],wall[j,k]] for j in (0,1)],colors=[GOLD,BLUE],radii=.008))
    finish(rec,path)
if __name__=='__main__':main()
