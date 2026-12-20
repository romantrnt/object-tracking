"""UTIL (Zhao et al.) trial 6. Points withheld when missing. No interpolated radio output."""
from recordings import *
from common import get
def main():
    rr.set_strict_mode(True)
    key='const4-trial6-tdoa2-traj1'
    charts=[('tag','Antenna position error   /   mm'),('delta','Signed radio residual   /   mm'),('packets','Packets in preceding 100 ms')]
    scene=bp.Spatial3DView(origin='/world',name='UTIL   /   trial 6   ·   Vicon in blue   ·   radio in violet',background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[6.4,-11.5,10.3],look_target=[0,0,1.4],eye_up=[0,0,1]))
    graphs=[bp.TimeSeriesView(origin='/'+name,name=caption) for name,caption in charts]
    bp0=bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*graphs),column_shares=[1.1,1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=3),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('flight',bp0)
    a=np.array(get(RUN/'tdoa/readout.json')['sites_m'])
    rec.log('world/anchors',rr.Points3D(a,colors=[WHITE],radii=.073,labels=[f'A{j}' for j in range(8)],show_labels=True),static=True)
    grid=[[[i,-4,0],[i,4,0]] for i in range(-3,5)]+[[[-3,i,0],[4,i,0]] for i in range(-4,5)]
    rec.log('world/grid',rr.LineStrips3D(grid,colors=[[53,73,91]],radii=[.006]),static=True)
    f=pd.read_csv(RUN/'tdoa/two-starts.csv.gz')
    q=f[f.key==key].reset_index(drop=True)
    ref=vecs(q,'ref')
    tag=vecs(q,'tag')
    # Static overview is explicitly separated from the current sample.
    rec.log('world/path',rr.Points3D(ref[q.ref],colors=[[45,100,149]],radii=.023),static=True)
    rec.log('world/estimates',rr.Points3D(tag[q.release],colors=[[114,84,149]],radii=.017),static=True)
    h=np.load(RUN/'tdoa/series'/(key+'.npz'))
    i,j=h['i'],h['j']
    for m,c in [(0,GOLD),(2,RED),(6,PURPLE)]:
        keep=(i==m)&(j==m+1)&np.isfinite(h['residual_m'])
        rec.log(f'delta/A{m}',rr.SeriesPoints(colors=[c],marker_sizes=[1.8],names=[f'{m} → {m+1}']),static=True)
        rec.send_columns(f'delta/A{m}',indexes=[rr.TimeColumn('motion',duration=h['t'][keep])],columns=rr.Scalars.columns(scalars=h['residual_m'][keep]*1e3))
    sel=q.ref&q.release
    plot(rec,'tag/current',q.final_mm[sel],q.t[sel],PURPLE,'Scored',True)
    plot(rec,'packets/count',q['count'],q.t,AQUA,'Received')
    for k,row in q.iterrows():
        rec.set_time('motion',duration=float(row.t))
        for name,ok,p,col in [('reference',row.ref,ref,BLUE),('radio',row.release,tag,PURPLE)]:
            rec.log('world/'+name,rr.Points3D([p[k]],colors=[col],radii=.082) if ok else rr.Clear.flat())
        rec.log('world/delta',rr.LineStrips3D([[ref[k],tag[k]]],colors=[GOLD],radii=.015) if sel[k] else rr.Clear.flat())
    finish(rec,path)
if __name__=='__main__':main()
