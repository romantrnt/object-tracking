"""Spatial alignment and deadline errors on the same measured human route."""
from recordings import *
from common import norm,get,ROOT
def main():
    meta=get(ROOT/'library/datasets/Passive/spec.json')
    A=np.array([a['location'] for a in meta['antennas']])
    dx=np.array([a['rightvector'] for a in meta['antennas']])
    rr.set_strict_mode(True)
    a=pd.read_csv(RUN/'passive/poses-nw.csv').query("key=='walk' & width==1 & model=='bartlett'")
    b=pd.read_csv(RUN/'passive/poses-empty.csv').query("key=='walk' & width==1 & model=='bartlett'")
    u=pd.read_csv(RUN/'passive/quiet-slots.csv').query("key=='walk'")
    timeline=a.end.to_numpy()
    assert np.array_equal(timeline,b.end) and np.array_equal(timeline,u.sec+1)
    p=a[['x','y']].values
    q=a[['x_est','y_est']].values
    stale=b[['x_est','y_est']].values
    np.testing.assert_allclose(norm(q-p),a.error_end,atol=1e-8)
    np.testing.assert_allclose(norm(stale-p),b.error_end,atol=1e-8)
    plane=lambda v:np.c_[v,np.full(len(v),-.5)]
    scene=bp.Spatial3DView(origin='/world',name='ESPARGOS-0007   /   prism projected to XY   /   metres',background=[17,22,30],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[1.2,2.96,11.9],look_target=[1.2,3.44,-.5],eye_up=[0,1,0]))
    charts=[('fix','Position error at deadline   /   m'),('age','Source age at deadline   /   ms'),('change','Adjacent-packet decorrelation')]
    views=[bp.TimeSeriesView(origin='/'+k,name=name) for k,name in charts]
    bpt=bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*views),column_shares=[1.08,1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=6.),bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('passive',bpt)
    rec.log('credit',rr.TextDocument('F. Euchner, D. Kellner, P. Stephan and S. ten Brink (2025), ESPARGOS-0007 V1, https://doi.org/10.18419/DARUS-4973, CC BY 4.0. Projected reference and independent estimates, no object or beam.'),static=True)
    for j in np.arange(-3,6):line(rec,'gridX'+str(j),[[j,-.5,-1.1],[j,7.5,-1.1]],[45,58,72],.007)
    for j in np.arange(8):line(rec,'gridY'+str(j),[[-3.,j,-1.1],[5.,j,-1.1]],[45,58,72],.007)
    for j in range(4):
        line(rec,'receiver'+str(j),[A[j]-.18*dx[j],A[j]+.18*dx[j]],WHITE,.046)
    line(rec,'reference',plane(p),[64,123,164],.013)
    chart=pd.read_csv(RUN/'passive/quiet.csv').query("key=='empty' and metric=='decorrelation'").threshold.iloc[0]
    for arr,label,color in [(a.error_end,'Walk background',PURPLE),(b.error_end,'Empty background',RED)]:plot(rec,'fix/'+label.replace(' ','_'),arr,timeline,color,label)
    plot(rec,'age/mean',a.age_ms,timeline,GOLD,'Mean capture')
    plot(rec,'age/last',a.last_gap_ms,timeline,AQUA,'Last packet')
    plot(rec,'change/score',u.decorrelation,timeline,BLUE,'Observed')
    plot(rec,'change/limit',np.full(len(u),chart),timeline,GOLD,'Quiet P99')
    P,Q,S=map(plane,[p,q,stale])
    for i,end in enumerate(timeline):
        rec.set_time('motion',duration=float(end))
        rec.log('world/coordinates',rr.Points3D([P[i],Q[i],S[i]],colors=[BLUE,PURPLE,RED],radii=[.096,.085,.082]))
        rec.log('world/residual',rr.LineStrips3D([[P[i],Q[i]],[P[i],S[i]]],colors=[PURPLE,RED],radii=.025))
        trail=slice(max(0,i-8),i+1)
        if i:rec.log('world/history',rr.LineStrips3D([P[trail],Q[trail]],colors=[BLUE,PURPLE],radii=.028))
    finish(rec,path)
if __name__=='__main__':main()
