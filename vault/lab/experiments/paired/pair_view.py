"""Device-keyed Rerun inspection. No line or held pose across loss or a new visit."""
from recordings import *
from common import ROOT,norm
from room import IDS,truth
from wire import decode
from plates_pair import table
import gzip
def point(w):return [w[0],10.,w[1]]
def main():
    rr.set_strict_mode(True)
    src=table('DP-001')/'visits-first'
    with gzip.open(src/'poses.jsonl.gz','rb') as f:rows=[decode(x) for x in f]
    indexed={(m['pose_us']//10000,m['device_id']):m for m in rows}
    assert len(indexed)==len(rows)==1600
    fig=bp.Spatial3DView(origin='/world',name='Y = 10 m    /    wall, tips and rays',background=[18,25,35],
        line_grid=bp.LineGrid3D(visible=False),eye_controls=bp.EyeControls3D(position=[8.6,1.5,5.6],look_target=[5,7.3,1.48],eye_up=[0,0,1]))
    plots=[bp.TimeSeriesView(origin='/'+k,name=title) for k,title in [
        ('states','3  current     2  preview     1  held back     0  absent'),
        ('tip','Internal tip error    /    mm'),
        ('hits','Wall X when issued    /    m')]]
    blue=bp.Blueprint(bp.Horizontal(fig,bp.Vertical(*plots),column_shares=[1.02,1]),
        bp.TimePanel(state='expanded',timeline='motion',playback_speed=.4),
        bp.BlueprintPanel(state='collapsed'),bp.SelectionPanel(state='collapsed'),auto_views=False)
    rec,path=begin('pair',blue)
    line(rec,'wall',[[2,10,0],[8,10,0],[8,10,3],[2,10,3],[2,10,0]],GREY,.012)
    for i in (1,2):line(rec,'Z'+str(i),[[2,10,i],[8,10,i]],[64,81,100],.006)
    for i in range(3,8):line(rec,'X'+str(i),[[i,10,0],[i,10,3]],[64,81,100],.006)
    score=pd.read_csv(src/'timeline.csv')
    # Inspect the middle of the recording. Start where both objects have acquired a valid estimate.
    for j,(d,c) in enumerate(zip(IDS,(BLUE,GOLD))):
        g=truth(d)
        s=score[(score.device_id==d)&(score.time_ms>=1200)]
        t=s.time_ms.to_numpy()/1000
        rows=[indexed[k,d] for k in range(120,800)]
        states=np.array([0 if m['reason']=='absent' else {'unavailable':1,'predicted':2,'current':3}[m['status']] for m in rows])
        plot(rec,'states/'+d,states+(j-.5)*.11,t,c,d,markers=True)
        keep=s.tip_mm.notna().to_numpy()
        plot(rec,'tip/'+d,s.tip_mm.to_numpy()[keep],t[keep],c,d,markers=True)
        hit_x=np.array([m['wall_xz_m'][0] if m['valid']['wall'] else np.nan for m in rows])
        keep=np.isfinite(hit_x);plot(rec,'hits/'+d,hit_x[keep],t[keep],c,d,markers=True)
        seen=False
        for k,m in enumerate(rows,120):
            rec.set_time('motion',duration=k/100.)
            node='world/'+d
            if not m['valid']['tip']:
                if seen:
                    for child in ('arm','ray','body','hit'):rec.log(node+'/'+child,rr.Clear())
                seen=False;continue
            assert m['valid']['wall'] and m['visit']>0
            measured=np.array(m['tip_m']);target=point(m['wall_xz_m'])
            err=norm(measured-g['tip'][k])*1000
            assert abs(err-s.tip_mm.iloc[k-120])<1e-7
            colour=c if m['status']=='current' else GREY
            rec.log(node+'/arm',rr.LineStrips3D([[m['centre_m'],measured]],colors=[colour],radii=.028))
            rec.log(node+'/ray',rr.LineStrips3D([[measured,target]],colors=[colour],radii=.007))
            rec.log(node+'/body',rr.Points3D([m['centre_m']],radii=.059,colors=[colour],
                labels=[d+'   /   '+str(m['visit'])+'   '+m['status']],show_labels=True))
            rec.log(node+'/hit',rr.Points3D([target],radii=.033,colors=[colour]))
            seen=True
    finish(rec,path)
if __name__=='__main__':main()
