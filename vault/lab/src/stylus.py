"""Secondary analysis of public measurements. All coordinate calculations stay in SteamVR axes.
K. Rijnieks (2026), Lighthouse Stylus: Tracking Characterization Dataset, CC BY 4.0.
https://doi.org/10.5281/zenodo.23338806  •  GitLab snapshot recorded below.
"""
import tarfile,io,hashlib,math
import pandas as pd
from itertools import combinations
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation as Rot
from common import *
REV='162d9f7506554e409e2cabe0b2321be80f4fa084'
CHECK='e3e50240332aa9b282797453e2a0f69e7b9b462486fa18c20211c81cbe670b9d'
SOURCE='https://gitlab.com/kriwkrow/lighthouse-stylus-dataset'
ARCHIVE=ROOT/'library'/'datasets'/('stylus-'+REV+'.tar.gz')
SETUPS=['1LH','2LHD','3LHC','4LHC']
LEVER=np.array([.17744/np.sqrt(2),-.17744/np.sqrt(2),.0115])
def read_archive():
    # Never unpack or run foreign code. Check the downloaded archive and supplier's inventory.
    assert sha(ARCHIVE)==CHECK
    with tarfile.open(ARCHIVE,'r:gz') as tar:
        files={item.name.split('/',1)[1]:tar.extractfile(item).read() for item in tar if item.isfile() and '/' in item.name}
    valid={}
    for line in files['SHA256SUMS'].decode().splitlines():
        digest,name=line.split(maxsplit=1)
        assert name in files and hashlib.sha256(files[name]).hexdigest()==digest,name
        valid[name]=digest
    assert 'license: CC-BY-4.0' in files['CITATION.cff'].decode()
    assert len([k for k in valid if k.startswith('data/')])==17
    return files,valid

def lag_score(y):
    # Normalized within-capture lag-1 dot product. Correlation of the sequence, not proof of noise cause.
    y=y-y.mean(axis=1,keepdims=True)
    dot=lambda a,b:(a*b).sum(axis=(1,2))
    a,b=y[:,:-1],y[:,1:]
    return dot(a,b)/np.sqrt(dot(a,a)*dot(b,b))

def session(s,b,read):
    base=f'data/{s}_Session{b}'
    data,summary=read(base+'_raw'),read(base+'_summary')
    assert (len(data),len(summary))==(3600,60)
    assert np.array_equal(data.point_index,np.arange(1,61).repeat(60)) and np.array_equal(data.frame,np.tile(np.arange(1,61),60))
    assert np.array_equal(summary.point_index,np.arange(1,61)) and (summary.n_frames==60).all()
    assert np.allclose(summary.x_cmd_mm,summary.machine_x_mm)
    R=data[[f'r{i}{j}' for i in range(3) for j in range(3)]].values.reshape(-1,3,3)
    t=data[['trk_X_m','trk_Y_m','trk_Z_m']].values
    P=data[['X_m','Y_m','Z_m']].values
    q=data[['qx','qy','qz','qw']].values
    Q=Rot.from_quat(q).as_matrix()
    T=t+R@LEVER
    orth=np.abs(tr(R)@R-np.eye(3)).max()
    # Published CSV is rounded to six decimals. Check both decodings against all frames.
    diff=norm((T-P)*1e6)
    qdiff=norm((t+Q@LEVER-P)*1e6)
    assert orth<5e-6 and diff.max()<3 and qdiff.max()<3
    xyz=P.reshape(60,60,3)*1000
    dt=np.diff(data.t_ms.values.reshape(60,60),axis=1)
    assert (dt>=0).all()
    stated=summary[['X_meas_m','Y_meas_m','Z_meas_m']].values*1000
    averaged=xyz.mean(1)
    mismatch=norm(averaged-stated)*1000
    assert mismatch.max()<2
    # Same intervals, three distinct statistics. Keep all reported y including first arrivals.
    jitter=norm(np.diff(xyz,axis=1).std(1))/np.sqrt(2)
    dispersion=norm(xyz.std(1))
    rho=lag_score(xyz)
    centered=np.linspace(-1,1,60)[None,:,None]
    residuals=xyz-(xyz*centered).sum(1,keepdims=True)*centered/(centered**2).sum()
    rhores=lag_score(residuals)
    measures=summary[['point_index','test_type','segment','rep','role','x_cmd_mm','interval_mm']].copy()
    measures['setup']=s;measures['session']=b
    for name,v in dict(jitter_mm=jitter,spread_mm=dispersion,lag1=rho,detrended_lag1=rhores,
                median_event_gap_ms=np.median(dt,axis=1),max_event_gap_ms=dt.max(1),
                mean_residual_um=mismatch,transform_um=diff.reshape(60,60).max(1),quat_um=qdiff.reshape(60,60).max(1)).items():
        measures[name]=v
    pairs=[]
    for (kind,seg,rep),group in measures.groupby(['test_type','segment','rep']):
        assert sorted(group.role)==['ref','target']
        i,j=[group.index[group.role==r][0] for r in ('ref','target')]
        dist=group.interval_mm.iloc[0]
        assert dist==measures.x_cmd_mm.iloc[j]-measures.x_cmd_mm.iloc[i]
        pairs.append(dict(setup=s,session=b,test=kind,segment=seg,rep=rep,start_mm=measures.x_cmd_mm.iloc[i],
            interval_mm=dist,ref=i+1,target=j+1,summary_error_mm=norm(stated[i]-stated[j])-dist,
            raw_error_mm=norm(averaged[i]-averaged[j])-dist,
            first_frame_error_mm=norm(xyz[i,0]-xyz[j,0])-dist,
            tracker_origin_error_mm=norm((t.reshape(60,60,3).mean(1)[i]-t.reshape(60,60,3).mean(1)[j])*1000)-dist))
    return measures,pairs,dt

def recovery(read,path):
    q=read('data/occlusion_recovery_2026-07-20')
    assert list(q.trial)==list(range(1,11))
    x=q[['X_m','Y_m','Z_m']].values*1000
    offset=x-x.mean(axis=0)
    q['centroid_mm']=norm(offset)
    dist=cdist(x,x)
    i,j=np.unravel_index(dist.argmax(),dist.shape)
    # No pre-cover reference. For any fixed truth u, max(||x_i-u||,||x_j-u||) >= ||x_i-x_j||/2.
    D=dist[i,j]
    r=read('results/occlusion_summary').iloc[0]
    assert abs(r.max_separation_mm-D)<1e-9 and abs(q.centroid_mm.max()-r.max_deviation_mm)<1e-9
    half=D/2
    q['midpoint_mm']=norm(x-(x[i]+x[j])/2)
    q['loo_half_diameter_mm']=[np.delete(np.delete(dist,k,0),k,1).max()/2 for k in range(len(q))]
    q.to_csv(path/'recoveries.csv',index=False)
    pd.DataFrame(dist,index=q.trial,columns=q.trial).to_csv(path/'separation.csv')
    # Exact small-n search. Any set within a common radius of 20 mm is a clique of the 40 mm graph.
    admissible=max(n for n in range(1,11) if any(dist[np.ix_(k,k)].max()<=40 for k in combinations(range(10),n)))
    return dict(n=len(q),pair=[int(i+1),int(j+1)],diameter_mm=D,lower_bound_mm=half,midpoint_upper_mm=q.midpoint_mm.max(),
        centroid_mean_mm=q.centroid_mm.mean(),centroid_max_mm=q.centroid_mm.max(),leave_one_out_min_mm=q.loo_half_diameter_mm.min(),
        max_count_possible_20mm_pair_condition=admissible)

def run():
    path=folder('stylus')
    files,valid=read_archive()
    def read(k):return pd.read_csv(io.BytesIO(files[k+'.csv']))
    dump(path/'provenance.json',dict(title='Lighthouse Stylus: Tracking Characterization Dataset',creator='Krisjanis Rijnieks',
        version='2.1.0',doi='10.5281/zenodo.23338806',license='https://creativecommons.org/licenses/by/4.0/',
        source=SOURCE+'/-/tree/'+REV,archive=ARCHIVE.relative_to(ROOT),sha256=CHECK,
        design='Eight axis sessions, 2026-08-23. Separate fixed occlusion returns, 2026-07-20.',
        modifications='Independent transforms, pairs, serial diagnostics and geometric limits in mm. Original archive retained unchanged.',
        reported_lever_m=LEVER,digests=valid))
    C=[];P=[];D=[]
    for setup in SETUPS:
        for b in 'AB':
            measures,pairs,dt=session(setup,b,read)
            C.append(measures);P+=pairs;D.append(dt)
    c,p,d=pd.concat(C),pd.DataFrame(P),np.vstack(D)
    c.to_csv(path/'captures.csv',index=False)
    p.to_csv(path/'intervals.csv',index=False)
    np.savez_compressed(path/'event_gaps.npz',dt_ms=d)
    rows=[]
    for setup in SETUPS:
        a=c[c.setup==setup];z=p[p.setup==setup]
        ld=z[z.test=='LD'];nld=z[z.test=='NLD']
        assert [len(ld),len(nld),len(a)]==[30,30,120]
        def slope(x,label):
            fit=x.groupby('interval_mm')[label].mean()
            return np.polyfit(fit.index,fit.values,1)[0]
        coef=slope(ld,'summary_error_mm')
        nld_sd=nld.summary_error_mm.std(ddof=0)
        vals=[(coef,'ld_fits','slope'),(nld_sd,'nld_summary','sd_mm'),(a.jitter_mm.mean(),'jitter_summary','mean_mm')]
        for value,file,col in vals:
            ref=read('results/'+file).set_index('setup').loc[setup,col]
            assert abs(value-ref)<1e-10,(value,ref)
        rows.append(dict(setup=setup,jitter_mm=a.jitter_mm.mean(),spread_mm=a.spread_mm.mean(),median_lag1=a.lag1.median(),
            median_detrended_lag1=a.detrended_lag1.median(),nld_sd_mm=nld_sd,nld_mean_mm=nld.summary_error_mm.mean(),
            slope_mm_per_m=coef*1000,raw_slope_mm_per_m=slope(ld,'raw_error_mm')*1000,
            slope_A=slope(ld[ld.session=='A'],'raw_error_mm')*1000,slope_B=slope(ld[ld.session=='B'],'raw_error_mm')*1000,
            max_abs_interval_mm=z.raw_error_mm.abs().max(),interval_pass_1=int((z.raw_error_mm.abs()<=1).sum()),
            interval_pass_20=int((z.raw_error_mm.abs()<=20).sum()),n_pairs=len(z)))
    table=pd.DataFrame(rows)
    table.to_csv(path/'comparison.csv',index=False)
    limits=recovery(read,path)
    dump(path/'checks.json',dict(inventory=len(valid),frames=len(c)*60,captures=len(c),intervals=len(p),
        transform_max_um=c.transform_um.max(),quaternion_max_um=c.quat_um.max(),average_max_um=c.mean_residual_um.max(),
        pair_disagreement_um=1000*(p.raw_error_mm-p.summary_error_mm).abs().max(),
        median_lag1=c.lag1.median(),median_detrended_lag1=c.detrended_lag1.median(),
        event_gap_quantiles_ms=np.quantile(d,[.5,.95,.99,1]),returns=limits))
    print(table.round(4).to_string(index=False))
    print(get(path/'checks.json'))
if __name__=='__main__':run()
