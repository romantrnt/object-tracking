"""UTIL v1.0 secondary analysis. Preserve raw range differences in the source coordinate frame.
Zhao, Goudar, Qiao & Schoellig, 2024. IJRR 43(10), 1443–1456. See tools/public_util.py.
"""
import re, gzip, io, pandas as pd, hashlib, zlib
from scipy.spatial.transform import Rotation as Rot
from common import *

BASE=ROOT/'library'
FILES=BASE/'datasets'/'UTIL-v1'
CAT=get(BASE/'catalog'/'util-data.json')
LEV=np.array([-.01245,.00127,.0908])
PRINTED=np.array([-.012,.001,.091])
CONDS={1:'baseline',2:'wood',3:'metal',4:'combined',5:'moving-5',6:'moving-6',7:'manual'}
def read(name):
    item=CAT['items'][name+'.gz']
    val=gzip.decompress((FILES/(name+'.gz')).read_bytes())
    assert hashlib.sha256(val).hexdigest()==item['raw_sha256'] and len(val)==int(item['Size'])
    assert f'{zlib.crc32(val):08X}'==item['CRC']
    return val
def coords(name):
    return {p[0]:np.array(p[1:],dtype=float) for line in read(name).decode().splitlines() if line for p in [line.split(',')]}
def anchors():
    v=coords('anchor_const4_survey.txt')
    a=np.stack([v[f'an{i}_p'] for i in range(8)])
    q=np.load(io.BytesIO(read('anchor_const4.npz')),allow_pickle=False)
    np.testing.assert_allclose(a,q['an_pos'],rtol=0,atol=2e-11)
    assert read('anchor_const4.txt')
    return a

def static(dest):
    rows=[];direct=[]
    for file in sorted(FILES.glob('*_data.csv.gz')):
        stem=file.name.split('_data.')[0]
        p=coords(stem+'_pose.txt')
        df=pd.read_csv(io.BytesIO(read(stem+'_data.csv')))
        d=norm(p['an2_p']-p['tag_p'])-norm(p['an1_p']-p['tag_p'])
        gap=norm(p['an1_p']-p['an2_p'])
        if '-an' in stem:
            material,form=stem.split('-an',1)
            obs='an'+form.split('-')[0]
        else:
            material='clear'
            obs='baseline' if stem=='los-data' else 'angle' if stem.startswith('angle') else 'distance'
        def residual(name,sign):
            y=df[name].dropna().values
            assert np.isfinite(y).all()
            return sign*y-d
        # Orient both sequences as d2 - d1. No assertion of simultaneous samples across columns.
        e=residual('tdoa12',1);u=residual('tdoa21',-1)
        if len(e)==0 or len(u)==0:print('No solution',stem,len(e),len(u))
        for label,err in [('12',e),('21',u)]:
            if len(err):
                direct.append(dict(recording=stem,material=material,path=obs,order=label,n=len(err),
                    median_mm=np.median(err)*1e3,abs95_mm=np.percentile(abs(err),95)*1e3,
                    within20=(abs(err)<=.02).mean(),q10=np.quantile(err,.1),q90=np.quantile(err,.9)))
        rows.append(dict(recording=stem,material=material,path=obs,
            record_number=0 if stem=='los-data' else int(re.search(r'(\d+)$',stem)[1]),truth_m=d,between_m=gap,
            d12=len(e),d21=len(u),median12_mm=np.median(e)*1000 if len(e) else np.nan,
            median21_mm=np.median(u)*1000 if len(u) else np.nan,
            abs95_mm=np.percentile(abs(e),95)*1e3 if len(e) else np.nan,
            iqr_mm=np.ptp(np.quantile(e,[.25,.75]))*1e3 if len(e) else np.nan,
            snr1=df.snr_an1.median(),snr2=df.snr_an2.median(),pd1_db=df.power_dif_an1.median(),pd2_db=df.power_dif_an2.median(),
            inter1_mm=(df.an1_tof.median()-gap)*1e3,inter2_mm=(df.an2_tof.median()-gap)*1e3))
    f=pd.DataFrame(rows)
    assert len(f)==97
    f.to_csv(dest/'static.csv',index=False)
    pd.DataFrame(direct).to_csv(dest/'directions.csv',index=False)
    tab=f.groupby(['path','material']).agg(count=('recording','size'),n12=('d12','sum'),obs=('median12_mm','count'),
        med_mm=('median12_mm','median'),min_mm=('median12_mm','min'),max_mm=('median12_mm','max'),
        abs95_mm=('abs95_mm','median'),tag_power_db=('pd1_db','median'),inter_mm=('inter1_mm','median'))
    tab.to_csv(dest/'materials.csv')
    print(tab.round(2).to_string(),flush=True)
def capture(name):
    data=pd.read_csv(io.BytesIO(read(name)),usecols=['t_tdoa','idA','idB','tdoa_meas','t_pose','pose_x','pose_y','pose_z',
        'pose_qx','pose_qy','pose_qz','pose_qw','t_acc','t_gyro'])
    obs=data.dropna(subset='t_tdoa')
    c=obs[['t_tdoa','idA','idB','tdoa_meas']].to_numpy()
    p=data.dropna(subset='t_pose')
    v=p[['t_pose','pose_x','pose_y','pose_z','pose_qx','pose_qy','pose_qz','pose_qw']].to_numpy()
    assert np.isfinite(c).all() and np.isfinite(v).all()
    assert (np.diff(v[:,0])>0).all() and (np.diff(c[:,0])>0).all(),name
    assert (c[:,1]!=c[:,2]).all() and (c[:,1:3]>=0).all() and (c[:,1:3]<8).all()
    assert abs(norm(v[:,4:])-1).max()<1.e-4
    assert 40<v[-1,0]<200,(name,v[-1,0])
    return c,v,len(data.t_acc.dropna()),len(data.t_gyro.dropna())
def interpolate(t,p,q,maxgap=.02):
    """Only bracketed times, no extrapolation. Linear interpolation of antenna coordinates."""
    k=np.searchsorted(t,q,side='right').clip(1,len(t)-1)
    dt=t[k]-t[k-1]
    f=(q-t[k-1])/dt
    eligible=(f>=0)&(f<=1)&(dt<=maxgap)
    return p[k-1]+f[:,None]*(p[k]-p[k-1]),eligible
def signed(a,i,j,s):
    return norm(s-a[j])-norm(s-a[i])
def residual_summary(err):
    mm=1000*err
    if not len(mm):return dict(median_mm=np.nan,p95_mm=np.nan,q05_mm=np.nan,q95_mm=np.nan,max_mm=np.nan,frac20=np.nan)
    return dict(median_mm=np.median(mm),p95_mm=np.percentile(abs(mm),95),
        q05_mm=np.percentile(mm,5),q95_mm=np.percentile(mm,95),max_mm=np.max(abs(mm)),frac20=np.mean(abs(mm)<=20))
def split_key(key):
    t,m,s=re.fullmatch(r'const4-trial([1-7])-tdoa([23])-(?:traj|manual)([1-3])',key).groups()
    return dict(key=key,trial=int(t),mode=int(m),track=int(s),condition=CONDS[int(t)])

def evaluate():
    dest=folder('tdoa')
    static(dest)
    assert len(CAT['items'])==236
    a=anchors()
    results=[];pairs=[];clocks=[];evidence=[]
    archive=folder('tdoa/series')
    for name in sorted(FILES.glob('const4*.csv.gz')):
        key=name.name.split('.')[0]
        info=split_key(key)
        o,t,acc_n,gyro_n=capture(key+'.csv')
        times=o[:,0]
        i,j=o[:,1:3].astype(int).T
        ref=t[:,0]
        p=t[:,1:4]
        R=Rot.from_quat(t[:,4:]).as_matrix()
        sensor=p+R@LEV
        s,ok=interpolate(ref,sensor,times)
        err=o[:,3]-signed(a,i,j,s)
        assert ok.sum()>0
        good=err[ok]
        valid=(i==2)&(j==3)
        dw=np.diff(ref)
        never=np.r_[0,np.sort(times[valid]),times[-1]]
        b=np.diff(never)
        windows=int(times[-1]*10)
        grid=np.arange(windows+1)/10
        events=np.histogram(times,bins=grid)[0]
        edge=np.histogram(times[valid],bins=grid)[0]
        s0=dict(**info,seconds=times[-1],inertial_acc=acc_n,gyro=gyro_n,poses=len(t),observations=len(o),
            referenced=int(ok.sum()),excluded=int((~ok).sum()),pose_median_ms=1e3*np.median(dw),pose_max_gap_ms=1e3*dw.max(),
            pair23=int(valid.sum()),pair23_max_gap_s=b.max(),windows=windows,silent_100ms=int((events==0).sum()),
            without23=int((edge==0).sum()),tdoa_rate_hz=len(o)/times[-1],**residual_summary(good))
        results.append(s0)
        for tag in np.unique(i*10+j):
            use=(i*10+j)==tag
            selected=use&ok
            count=np.histogram(times[use],bins=grid)[0]
            pairs.append(dict(**info,i=int(tag//10),j=int(tag%10),received=int(use.sum()),n=selected.sum(),
                zero_bins=int((count==0).sum()),bins=windows,**residual_summary(err[selected])))
        # Comparison on the intersection of eligible times under every time shift.
        possibilities={}
        both=ok.copy()
        for label,h,pos in [('base',0.,sensor),('centre',0.,p),('rounded',0.,p+R@PRINTED),
                 ('advance11ms',.011,sensor),('delay11ms',-.011,sensor)]:
            S,match=interpolate(ref,pos,times+h)
            both&=match
            possibilities[label]=signed(a,i,j,S)
        for label,predict in possibilities.items():
            delta=1e3*abs(predict[both]-possibilities['base'][both])
            clocks.append(dict(**info,model=label,n=both.sum(),p95_change_mm=np.percentile(delta,95),
                max_change_mm=delta.max(),**residual_summary(o[both,3]-predict[both])))
        e=err.copy();e[~ok]=np.nan
        np.savez_compressed(archive/(key+'.npz'),t=times,i=i.astype('uint8'),j=j.astype('uint8'),obs_m=o[:,3],
            residual_m=e,reference_s=ref,antenna_m=sensor,center_m=p)
        print(key,len(o),len(good),round(s0['p95_mm'],2),int(valid.sum()),round(b.max(),3),flush=True)
    r=pd.DataFrame(results)
    assert len(r)==39
    r.to_csv(dest/'flights.csv',index=False)
    pd.DataFrame(pairs).to_csv(dest/'pairs.csv',index=False)
    df=pd.DataFrame(clocks);df.to_csv(dest/'alignment.csv',index=False)
    tab=r.groupby(['trial','mode']).agg(n=('track','size'),obs=('observations','sum'),paired=('referenced','sum'),p95_mm=('p95_mm','median'),
        q05_mm=('q05_mm','median'),q95_mm=('q95_mm','median'),valid_rate=('tdoa_rate_hz','median'),
        quiet23=('without23','sum'),windows=('windows','sum'))
    tab.to_csv(dest/'conditions.csv')
    print(tab.round(2).to_string())
    print('Medians over files',df.groupby('model')[['p95_change_mm','max_change_mm','p95_mm']].median().round(3))
    print('Totals',r[['observations','referenced','excluded','poses','windows']].sum().to_dict())
    dump(dest/'readout.json',dict(source=CAT['source'],release=CAT['release'],raw_manifest='library/catalog/util-data.json',
        paper='https://arxiv.org/abs/2203.14471v6',licence=CAT['access'],lever_m=LEV,printed_lever_m=PRINTED,
        sites_m=a,reference='Vicon poses received onboard. q xyzw. Linear interpolation after rotating the lever.',
        time='Seconds from the CSV converter. Exclude observations outside reference span or crossing a >20 ms reference gap.',
        tdoa='Measurement m, j distance minus i distance. Clock sensitivity shifts the query time by ±11 ms.',
        conditions=CONDS,warning='Residuals are individual range differences, not position errors or a validation of an optical blackout estimator.'))
if __name__=='__main__':evaluate()
