"""Independent metric audit of Cao & Dhekne's three UTrack3D examples.
Use the CC BY 4.0 release for this analysis. Details in channel.py and dataset.json.
"""
from channel import *
import itertools,pandas as pd
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize_scalar

# The archive maps [x,y,z] -> [z,-x,y]. It changes handedness, before the fitted proper rotation.
AXES=np.array([[0,0,1],[-1,0,0],[0,1,0]])
def read_reference(i):
    text=original(f'raw_data/test{i}/gt.csv').decode().splitlines()
    # FileProcessUtils starts at column 6 (0-based), step four. The third group is marker 2.
    assert text[6].split(',')[14:17]==['X','Y','Z'] and text[3].split(',')[14:17]==['2','2','2']
    a=pd.read_csv(io.StringIO('\n'.join(text[7:])),header=None,usecols=range(22))
    assert np.isfinite(a[[1,14,15,16]]).all().all() and (np.diff(a[1])>0).all()
    return a[1].to_numpy(),a[[14,15,16]].to_numpy()@AXES.T

def board_times(i):
    pref=f'raw_data/test{i}/'
    cfg=json.loads(original(pref+'expr_description.json'))
    rows=[]
    for file in cfg['cir_files']:
        lines=original(pref+file).decode().splitlines()
        data=np.array([s.split(',')[:8] for s in lines if len(s.split(','))==209],int)
        seq=data[:,3]
        assert np.all(np.diff(seq)>0) and seq[0]==1 and len(np.unique(data[:,1]))==1
        raw=data[:,5]*1e-6
        unwrapped=raw+np.r_[0,np.cumsum(np.diff(raw)<0)]*(2**40/(499.2e6*128))
        assert np.all(np.diff(unwrapped)>0)
        df=pd.DataFrame(dict(experiment=i,board=data[0,1],packet=seq,seconds=unwrapped-unwrapped[0],ticks_us=data[:,5]))
        rows.append(df)
    boards=pd.concat(rows,ignore_index=True)
    wide=boards.pivot(index='packet',columns='board',values='seconds')
    assert (wide.index==np.arange(1,len(wide)+1)).all() and wide.iloc[0].notna().all()
    return wide.median(axis=1).to_numpy()[:-1],boards # common sequence epoch. Tracker.py omits the final packet.

def record(i,kind='replay',positions=None):
    p=RUN/'channel'/f'test{i}.mat'
    raw=loadmat(p if kind=='replay' else io.BytesIO(original('output/tracking_results.mat')),squeeze_me=True)
    a,b,c,d=raw['align_indices']
    t,boards=board_times(i)
    ty,y=read_reference(i)
    x=raw['est_positions'] if positions is None else positions
    assert len(x)==len(t) and (np.diff(t)>0).all()
    if kind=='archive':
        assert i==2
        np.testing.assert_allclose(raw['gt_marker_positions'][:,6:9]@AXES.T,y,atol=1e-9,rtol=0)
    return dict(boards=boards,packet=np.arange(1,len(t)+1)[a:-b],t=t[a:-b]-t[a],x=x[a:-b],ty=ty-ty[c],y=y,
                ref=y[c:-d],gt_start=c,raw_samples=len(x),raw=raw)

def summary(e):
    p=1000*norm(e) if e.ndim>1 else 1000*e
    return dict(n=len(e),**dict(zip(['p50_mm','p90_mm','p95_mm','p99_mm','peak_mm'],np.percentile(p,[50,90,95,99,100]))),
                over20=int(sum(p>20)),over100=int(sum(p>100)))
def nearest_grid(x,y):
    """Equivalent to the reference evaluate_accuracy_ae.m objective without a scale fit."""
    xx=x-x.mean(0);yy=y-y.mean(0)
    tree=cKDTree(yy)
    angles=np.array(list(itertools.product(range(-5,6),repeat=3)))
    R=Rotation.from_euler('ZYX',angles,degrees=True).as_matrix()
    score=[tree.query(xx@q.T)[0].mean() for q in R]
    k=int(np.argmin(score))
    aligned=xx@R[k].T
    e,j=tree.query(aligned)
    return dict(x=aligned,y=yy,j=j,e=e,degrees=angles[k],rotation=R[k],mean_score_m=score[k])
def at(t,y,when):
    if when.min()<t[0] or when.max()>t[-1]:raise ValueError('No extrapolation')
    return np.stack([np.interp(when,t,u) for u in y.T],axis=-1)
def rigid(x,y):
    xm,ym=x.mean(0),y.mean(0)
    U,S,Vt=np.linalg.svd((x-xm).T@(y-ym))
    q=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt # row vectors
    return q,ym-xm@q,S

def register(a,fraction,free_offset=True):
    # One clock offset and one 6D transform. Exclude score samples when fitting the prefix.
    t,ty,x,y=[a[k] for k in ('t','ty','x','y')]
    n=int(len(x)*fraction)
    def score(offset,final=False):
        z=at(ty,y,t[:n]+offset)
        q,b,S=rigid(x[:n],z)
        mse=np.mean(norm(x[:n]@q+b-z)**2)
        if final:return dict(R=q,T=b,spectrum=S,offset_s=offset,train_count=n,fit_rms_mm=1000*np.sqrt(mse))
        return mse
    grid=np.linspace(-.6,.6,241)
    if free_offset:
        near=grid[np.argmin([score(lag) for lag in grid])]
        if abs(near)>.595:raise ValueError('Offset hits the search boundary')
        shift=minimize_scalar(score,bounds=(near-.005,near+.005),method='bounded',options={'xatol':1e-9}).x
    else:shift=0.
    return score(shift,True)
def paired(a,f):
    return a['x']@f['R']+f['T'],at(a['ty'],a['y'],a['t']+f['offset_s'])
def score_part(t,n):
    # The offset search inspects up to 600 ms ahead. Guard both sides before scoring.
    return t>=t[n-1]+1.25

def evaluate():
    out=folder('channel');epochs=[];scored=[];frames=[];metadata=[];fits=[]
    for i,kind in [(2,'archive'),(1,'replay'),(2,'replay'),(3,'replay')]:
        a=record(i,kind)
        uid=dict(test=i,kind=kind)
        if kind=='replay':epochs.append(a['boards'])
        grid=nearest_grid(a['x'],a['ref'])
        e,j=grid['e'],grid['j']
        if kind=='archive':
            saved=loadmat(io.BytesIO(original('matlab_analysis_scripts/results/tmp.mat')),squeeze_me=True)
            for key,key2 in [('aligned_est','x'),('aligned_true','y'),('errors','e')]:
                np.testing.assert_allclose(saved[key],grid[key2],atol=1e-10,rtol=0)
        np.testing.assert_allclose(cKDTree(grid['y']).query(grid['x'][::-1])[0],e[::-1],atol=1e-12)
        t=a['t'];y=a['y'];ty=a['ty'];x=a['x']
        metadata.append(dict(**uid,original=len(t),all_packets=a['raw_samples'],reference=len(a['ref']),angles=grid['degrees'],
            unique_matches=len(np.unique(j)),regressions=sum(np.diff(j)<0),rate_hz=(len(t)-1)/t[-1],
            radio_duration=t[-1],reference_duration=np.ptp(ty[a['gt_start']:a['gt_start']+len(a['ref'])])))
        def add(method,z,segment='crop'):
            scored.append(dict(**uid,segment=segment,method=method,**summary(z)))
        add('shape',e);add('reverse_shape',e[::-1]);add('reverse_query',cKDTree(grid['x']).query(grid['y'])[0])
        n=int(.4*len(t));test=score_part(t,n)
        rows=dict(**uid,index=np.arange(len(t)),packet=a['packet'],elapsed_s=t,nearest_gt_frame=j+a['gt_start'],
                  shape_mm=1000*e,reversed_shape_mm=1000*e[::-1],fit=np.arange(len(t))<n,held_out=test)
        add('shape',e[test],'later')
        # Keep the published spatial frame fixed. Test the two crop starts as a common time origin.
        # This is a clock assumption, separate from the fitted offset/registration comparison below.
        for offset,name in [(0.,'start'),(.1,'lag'),(-.1,'lead')]:
            target=at(ty,y,t+offset)-a['ref'].mean(0)
            for rev,f in [(False,grid['x']),(True,grid['x'][::-1])]:
                k=name+('_back' if rev else '_forward')
                add(k,f-target)
                rows[k+'_mm']=1000*norm(f-target)
            if not offset:
                for axis,v in enumerate('xyz'):
                    rows['grid_'+v+'_m']=grid['x'][:,axis];rows['crop_'+v+'_m']=target[:,axis]
        for label,fraction,free in [('full',1.,True),('prefix',.40,True),('crop_start',.40,False)]:
            fit=register(a,fraction,free)
            fits.append(dict(**uid,method=label,**fit))
            p,q=paired(a,fit)
            delta=fit['offset_s']
            if label=='full':
                # Lock the transformation for every control, including the reversed path.
                add('paired',p-q);add('reversed',p[::-1]-q)
                add('paired',p[test]-q[test],'later')
                add('paired_last100',p-at(ty,y,t+delta+.100))
                g=grid['x']-at(ty,y,t+delta)+a['ref'].mean(0)
                add('grid_paired',g)
                add('grid_reversed',grid['x'][::-1]-at(ty,y,t+delta)+a['ref'].mean(0))
                rows.update(paired_mm=1000*norm(p-q),reversed_mm=1000*norm(p[::-1]-q),grid_time_mm=1000*norm(g),
                            target_s=t+delta,nearest_time_s=ty[j+a['gt_start']])
                for axis,v in enumerate('xyz'):rows['est_'+v+'_m']=p[:,axis];rows['ref_'+v+'_m']=q[:,axis]
            else:
                add(label,p[test]-q[test],'later')
                rows[label+'_mm']=1000*norm(p-q)
                if label=='prefix':
                    add('prefix_early',p[test]-at(ty,y,t[test]+delta-.02),'later')
                    add('prefix_late',p[test]-at(ty,y,t[test]+delta+.02),'later')
        frames.append(pd.DataFrame(rows))
        print(uid,metadata[-1],flush=True)
    dump(out/'dataset.json',dict(source='Cao & Dhekne (2024), UTrack3D. 10.5281/zenodo.11496545. CC BY 4.0.',
        sha256=DIGEST,edits='Replayed CIRs, compared to stored example, recomputed directed closest points and paired traces.',
        experiment=metadata,fits=fits,axis_map=AXES,gt_group='CSV columns 15–17, 1-based. Marker 2.',
        caveats=['No shared hardware timestamps. Offset is fitted with a rigid transform. No scale or rate fit.',
                 'Predefined crop indices are taken from the archive. The first 40% and a 1.25 s buffer are excluded from later tests.',
                 'Markers and RF phase centre can have different lever arms. No absolute survey or unobserved room inference.']))
    tab=pd.DataFrame(scored)
    for name,df in [('score',tab),('epochs',pd.concat(epochs)),('correspondence',pd.concat(frames))]:
        df.to_csv(out/(name+'.csv'),float_format='%.12g',index=False)
    print(tab.pivot(index=['kind','test'],columns=['segment','method'],values='p90_mm').round(3).T)
if __name__=='__main__':evaluate()
