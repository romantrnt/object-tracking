"""One released example in the archived scoring frame. Reverse the sequence as a control."""
from recordings import *
from common import norm

def main():
    rr.set_strict_mode(True)
    data=pd.read_csv(RUN/'channel/correspondence.csv').query('kind=="archive"')
    t=data.elapsed_s.to_numpy()
    extract=lambda key:data[[key+'_'+k+'_m' for k in 'xyz']].to_numpy()
    ref,xyz=extract('crop'),extract('grid')
    scene=bp.Spatial3DView(origin='/world',name='UTrack3D   /   Test 2   /   aligned coordinates',background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[.22,-.83,.42],look_target=[.02,0,.02],eye_up=[0,0,1]))
    charts=[('shape','Closest point   /   mm'),('paired','At equal elapsed time   /   mm'),('offset','Chosen reference time minus query   /   ms')]
    views=[bp.TimeSeriesView(origin='/'+k,name=title) for k,title in charts]
    b=bp.Blueprint(bp.Horizontal(scene,bp.Vertical(*views),column_shares=[1.05,1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=.65),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('order',b)
    rec.log('credit',rr.TextDocument('Y. Cao and A. Dhekne, UTrack3D, 2024, doi:10.5281/zenodo.11496545. CC BY 4.0. Interpolated optical reference, order control and residuals. Crop starts define elapsed time.'),static=True)
    for j in range(-2,3):
        line(rec,'baseZ'+str(j),[[-.2,.1*j,-.165],[.2,.1*j,-.165]],[54,73,90],.00036)
        line(rec,'baseX'+str(j),[[.1*j,-.2,-.165],[.1*j,.2,-.165]],[54,73,90],.00036)
    line(rec,'reference',ref,BLUE,.0013)
    line(rec,'signal',xyz,PURPLE,.00095)
    for mode,arr,label,c in [('forward',xyz,'Recorded',PURPLE),('back',xyz[::-1],'Reversed',RED)]:
        start='start_'+mode+'_mm'
        np.testing.assert_allclose(norm(arr-ref)*1000,data[start],atol=1e-6)
        plot(rec,'paired/'+mode,data[start],t,c,label)
        plot(rec,'shape/'+mode,data['shape_mm' if mode=='forward' else 'reversed_shape_mm'],t,c,label)
    plot(rec,'offset/nearest',(data.nearest_time_s-t)*1000,t,GOLD,'Recorded')
    for i,when in enumerate(t):
        rec.set_time('motion',duration=float(when))
        rec.log('world/separation',rr.LineStrips3D([[ref[i],xyz[~i]]],colors=[RED],radii=.0012))
        rec.log('world/positions',rr.Points3D([ref[i],xyz[i],xyz[~i]],radii=[.006,.005,.0055],colors=[BLUE,PURPLE,RED]))
    finish(rec,path)

if __name__=='__main__':main()
