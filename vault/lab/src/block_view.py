"""Compare two ways of using exactly the same block pose by following a recorded draw."""
from recordings import *
from common import norm,tr

def main():
    rr.set_strict_mode(True)
    data=np.load(RUN/'block'/'first.npz')
    ref=np.load(RUN/'block'/'truth.npz')
    keys=[('room',PURPLE,'Room + UWB'),('registered_pose',AQUA,'Block pose'),('axis_slip',RED,'Slipped attitude')]
    scene=bp.Spatial3DView(origin='/world',name='Room   /   object, block and wall',background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[7.3,1.2,5.4],look_target=[5,7.3,1.5],eye_up=[0,0,1]))
    charts=[('wall_mm','Wall distance   /   mm'),('direction_deg','Direction error   /   °'),('bias_dps','Gyro bias error   /   °/s')]
    plots=[bp.TimeSeriesView(origin='/'+k,name=title) for k,title in charts]
    blue=bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*plots),column_shares=[1,1.02]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=.35),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('block',blue)
    t=data['room_index_ms']*.001
    true=ref['p'][1:len(t)+1]
    tip=true+ref['r'][1:len(t)+1]@TIP
    block=ref['block_p'][1:len(t)+1]
    target=data['room_true_wall']
    surface=lambda a:np.c_[a[:,0],np.repeat(10.,len(a)),a[:,1]]
    line(rec,'plane',[[2,10,0],[8,10,0],[8,10,3],[2,10,3],[2,10,0]],WHITE,.012)
    for i in range(3,8):line(rec,'x'+str(i),[[i,10,0],[i,10,3]],[61,76,91],.004)
    for i in [1,2]:line(rec,'z'+str(i),[[2,10,i],[8,10,i]],[61,76,91],.004)
    crop=(t>=1.39)&(t<=3.80)
    line(rec,'reference',surface(target[crop]),GREY,.009)
    line(rec,'block path',block[crop],GOLD,.009)
    line(rec,'hand path',true[crop],BLUE,.009)
    for k,c,label in keys:
        for m,_ in charts:plot(rec,m+'/'+k,data[k+'_'+m][crop],t[crop],c,label)
        np.testing.assert_allclose(norm(target-data[k+'_wall'])*1000,data[k+'_wall_mm'],atol=1e-8)
    for kind,name in charts:
        for tag,when in [('cover',1.50),('open',3.50)]:
            rec.log(kind+'/'+tag,rr.SeriesPoints(colors=[GOLD],marker_sizes=[3],names=[tag]),static=True)
            rec.send_columns(kind+'/'+tag,indexes=[rr.TimeColumn('motion',duration=[when])],columns=rr.Scalars.columns(scalars=[0.]))
    direct=surface(target)
    for j,when in enumerate(t):
        if not crop[j]:continue
        rec.set_time('motion',duration=float(when))
        rec.log('world/link',rr.LineStrips3D([[block[j],true[j]]],colors=[AQUA if 1.5<=when<3.5 else GREY],radii=.014))
        rec.log('world/arm',rr.LineStrips3D([[true[j],tip[j]]],colors=[BLUE],radii=.023))
        rec.log('world/reference ray',rr.LineStrips3D([[tip[j],direct[j]]],colors=[WHITE],radii=.004))
        rec.log('world/targets',rr.Points3D([block[j],true[j],direct[j]],radii=[.065,.05,.022],colors=[GOLD,BLUE,WHITE],
            labels=['B','H','Optics hidden' if 1.5<=when<3.5 else 'Direct view'],show_labels=True))
        for name,c,label in keys:
            x,y=data[name+'_wall'][j]
            rec.log('world/'+name,rr.Points3D([[x,10,y]],colors=[c],radii=.014))
    finish(rec,path)
if __name__=='__main__':main()
