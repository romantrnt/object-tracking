"""MILUV V1 simultaneous radio transactions. Shalaby et al., doi:10.25452/figshare.plus.28386041.v1, CC BY 4.0.
No Vicon derivatives, range truth or fused poses are sent to a navigation filter.
"""
from pathlib import Path
import os,sys,re,io,csv,gzip,zlib,hashlib,json,shutil
from collections import Counter
import pandas as pd
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from common import norm,dump,ROOT,sha
HERE=Path(__file__).resolve().parent
DATA=Path(os.getenv('MILUV',str(HERE.parent/'paired-inputs')))
RUNS={'one':'oneTagPerRobot_3_random_0','two':'default_3_random_0','cir':'cirObstacles_3_random_0'}
CLOCKS='tx1 rx1 tx2 rx2 tx3 rx3'.split()
KEY=['from_id','to_id']+[n+'_raw' for n in CLOCKS]
def load_set(name):
    spec=json.loads((DATA/(name+'.zip.selection.json')).read_text())
    d={}
    for path,r in spec['members'].items():
        b=gzip.decompress((DATA/(path+'.gz')).read_bytes())
        assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
        assert r['crc32']==f'{zlib.crc32(b):08x}'
        if path.endswith('.csv'):
            _,folder,sensor=path.split('/')
            robot=int(folder[-1])
            a=pd.read_csv(io.BytesIO(b),converters={k:float for k in KEY[2:]+[v+'_n' for v in KEY[2:]]})
            d[robot,sensor[:-4]]=a
    assert len(d)==12
    return d
def vectors(kind):
    s=(DATA/('devkit-'+kind+'.yaml')).read_text()
    if kind=='anchors':s=s.split('"0":\n',1)[1].split('\n\n')[0]
    return {int(k):np.array(json.loads(v),dtype=float) for k,v in re.findall(r'^\s+"(\d+)": "(\[.*?\])"',s,re.M)}
def diagnostics(d,r,ts,ant):
    f=d[r,'mocap'].sort_values('timestamp')
    t=f.timestamp.to_numpy()
    x=f[['pose.position.'+k for k in 'xyz']].values
    q=f[['pose.orientation.'+k for k in 'xyzw']].values
    assert np.all(np.diff(t)>0) and np.all(abs(norm(q)-1)<.01)
    j=np.clip(np.searchsorted(t,ts,'right'),1,len(t)-1)
    ok=(ts>=t[0])&(ts<=t[-1])&(t[j]-t[j-1]<=.05)
    p=np.column_stack([np.interp(ts,t,u) for u in x.T])
    u=Slerp(t,Rotation.from_quat(q))(np.clip(ts,t[0],t[-1])).apply(ant)
    return p+u,p,ok
def qtile(x,t=.95):
    return np.quantile(x,t,method='inverted_cdf') if len(x) else np.nan
def run(out):
    anchors=vectors('anchors');tags=vectors('tags')
    assert sorted(anchors)==list(range(6)) and sorted(tags)==[10,11,20,21,30,31]
    setup=pd.read_csv(DATA/'devkit-experiments.csv').set_index('experiment')
    transactions=[];station=[];intervals=[];cost=[];replays=[];records=[];checks=[];cal=[]
    for label,name in RUNS.items():
        d=load_set(name)
        f=setup.loc[name];assert f['num_robots']==3 and f['num_anchors']==6 and str(f['anchor_constellation'])=='0'
        tags_active=[10*u+a for u in (1,2,3) for a in range(f['num_tags_per_robot'])]
        frames=[];listens=[]
        for i in (1,2,3):
            raw=d[i,'uwb_range'].assign(logger=i)
            passive=d[i,'uwb_passive'].assign(logger=i)
            assert set(passive.my_id).issubset(tags)
            print('Listener rows in folder',i,len(passive),'own',int((passive.my_id//10==i).sum()),
                  'associated pairs',int(((passive.from_id//10==i)|(passive.to_id//10==i)).sum()),flush=True)
            assert ((raw.from_id//10==i)|(raw.to_id//10==i)).all()
            assert (raw.from_id//10!=raw.to_id//10).all()
            assert (raw.timestamp.diff().dropna()>=0).all()
            frames.append(raw);listens.append(passive)
            for sensor in ['mocap','imu_px4','uwb_range','uwb_passive']:
                vals=d[i,sensor].timestamp.to_numpy()
                records.append(dict(case=label,logger=i,stream=sensor,n=len(vals),min_s=min(vals),max_s=max(vals),
                     non_increasing=int(np.sum(np.diff(vals)<=0)),p99_gap_ms=1000*qtile(np.diff(vals),.99)))
        a=pd.concat(frames,ignore_index=True)
        assert sorted(set(a.from_id))==tags_active
        assert set(a.to_id)<=set(tags_active)|set(anchors)
        assert np.isfinite(a[KEY]).all().all()
        # One DS-TWR transaction may be recorded at both active endpoints. Use their six raw clock readings.
        grouped=a.groupby(KEY,sort=False,dropna=False)
        count=grouped.size()
        assert count.max()<=2 and not a.duplicated(KEY+['logger']).any()
        twice=count[count==2].index
        dup=grouped[['timestamp','range','range_raw']].agg(['min','max'])
        discrepancy=dup.xs('max',axis=1,level=1)-dup.xs('min',axis=1,level=1)
        merged=a.sort_values(['timestamp','logger']).drop_duplicates(KEY).copy()
        merged['copies']=grouped.timestamp.transform('size').loc[merged.index]
        assert (merged.loc[merged.to_id<6,'copies']==1).all()
        # Passive records are ingested to count shared parents, never as additional copies of a range.
        b=pd.concat(listens,ignore_index=True)
        parent=b[['from_id','to_id']+[k+'_raw_n' for k in CLOCKS]].copy()
        parent.columns=KEY
        ok=pd.MultiIndex.from_frame(parent).isin(pd.MultiIndex.from_frame(merged[KEY]))
        peer=merged[merged.to_id>=10]
        row=dict(case=label,raw=len(a),transactions=len(merged),peer=len(peer),peer_double=len(twice),
                 anchor=int((merged.to_id<6).sum()),duplicate_pct=100*(len(a)/len(merged)-1),
                 receiver_rows_initiated_elsewhere=int((a.from_id//10!=a.logger).sum()),
                 passive=len(b),listener_other_folder=int((b.logger!=b.my_id//10).sum()),passive_by_endpoint=int(((b.from_id//10==b.logger)|(b.to_id//10==b.logger)).sum()),
                 passive_devices=len(b.my_id.unique()),active_devices=len(a.from_id.unique()),matched_parent=int(ok.sum()),passive_distinct=len(parent[ok].drop_duplicates()),
                 max_time_delta_ms=1000*discrepancy.timestamp.max(),max_range_delta_mm=1000*discrepancy.range.max())
        print('Transactions',row,flush=True)
        transactions.append(row)
        # If a copy carries different calibration, expose the difference rather than silently averaging.
        for (u,v),q in merged.groupby(['from_id','to_id']):
            checks.append(dict(case=label,source=u,destination=v,transactions=len(q),copies=q.copies.sum(),
                               paired=int((q.copies==2).sum()),median_range_m=np.median(q.range)))
        visible=merged[merged.to_id<6].copy().sort_values('timestamp')
        # Only the common measured interval. 10 ms requests, no backward extrapolation before logs start.
        lo=max(d[i,'uwb_range'].timestamp.min() for i in [1,2,3])
        hi=min(d[i,'uwb_range'].timestamp.max() for i in [1,2,3])
        ticks=np.arange(np.ceil(100*lo),np.floor(100*hi)+1)/100
        for i in [1,2,3]:
            subset=visible[visible.from_id//10==i].copy()
            for tag_key in ['all']+[str(k) for k in tags_active if k//10==i]:
                u=subset if tag_key=='all' else subset[subset.from_id==int(tag_key)]
                ts=u.timestamp.values
                identical=[]
                for w in [50,80,120,280,500,1000]:
                    counts=np.zeros((len(ticks),6),dtype=int)
                    for key in range(6):
                        tt=ts[u.to_id==key]
                        counts[:,key]=np.searchsorted(tt,ticks,'right')-np.searchsorted(tt,ticks-w/1000,'right')
                    distinct=(counts>0).sum(axis=1)
                    intervals.append(dict(case=label,robot=i,tag=tag_key,history_ms=w,slots=len(ticks),
                       no_anchor=int((distinct==0).sum()),one_or_more=int((distinct>=1).sum()),
                       four_or_more=int((distinct>=4).sum()),all_six=int((distinct==6).sum()),
                       median_distinct=np.median(distinct),median_age_ms=1000*np.median((ticks-ts[np.maximum(np.searchsorted(ts,ticks,'right')-1,0)])[ticks>=ts.min()])))
                dt=1000*np.diff(ts)
                cost.append(dict(case=label,robot=i,tag=tag_key,ranges=len(u),rate_hz=(len(ts)-1)/(ts[-1]-ts[0]),
                      p50_gap_ms=qtile(dt,.50),p95_gap_ms=qtile(dt),p99_gap_ms=qtile(dt,.99),max_gap_ms=dt.max()))
            t=subset.timestamp.to_numpy();j=subset.to_id.to_numpy()
            station_pos=np.stack([anchors[k] for k in j]);arm=np.stack([tags[k] for k in subset.from_id])
            tag,body,ok=diagnostics(d,i,t,arm)
            opposite,_,alt=diagnostics(d,i,t,np.stack([tags[k^1] for k in subset.from_id]))
            radio=subset.range.to_numpy();uncal=subset.range_raw.to_numpy()
            ref=subset.gt_range.to_numpy()
            assert np.allclose(subset.bias,radio-ref,atol=1e-8) and np.allclose(subset.bias_raw,uncal-ref,atol=1e-8)
            valid=ok&alt&np.isfinite(ref+radio+uncal)
            geo=norm(tag-station_pos)
            cal.append(dict(case=label,robot=i,all=len(t),valid=valid.sum(),outside=(~ok).sum(),first_tag=int(min(subset.from_id)),
                p50_reference_mm=1000*qtile(abs(geo-ref)[valid],.5),p95_reference_mm=1000*qtile(abs(geo-ref)[valid]),
                p95_centre_mm=1000*qtile(abs(norm(body-station_pos)-ref)[valid]),
                p95_wrong_lever_mm=1000*qtile(abs(norm(opposite-station_pos)-ref)[valid])))
            for key in [-1,0,1,2,3,4,5]:
                pick=valid if key==-1 else valid&(j==key)
                if not pick.any():continue
                raw=(uncal-ref)[pick]*1000;corrected=(radio-ref)[pick]*1000
                station.append(dict(case=label,robot=i,anchor=key,n=len(corrected),
                    median_signed_mm=np.median(corrected),raw_p95_abs_mm=qtile(abs(raw)),cal_p95_abs_mm=qtile(abs(corrected)),
                    geo_p95_abs_mm=1000*qtile(abs(radio-geo)[pick]),over20=int((abs(corrected)>20).sum()),
                    mean_abs_gain_mm=np.mean(abs(raw)-abs(corrected))))
            # Reuse measured interarrival times only, no Vicon or radio value, for the downstream synthetic stress input.
            replays.append(pd.DataFrame(dict(case=label,robot=i,tag=subset.from_id.values,anchor=j,time_s=t)))
    for name,q in [('transactions',transactions),('anchors',station),('coverage',intervals),('gaps',cost),('pairs',checks),
                   ('clocks',records),('geometry',cal),('schedule',pd.concat(replays))]:
        pd.DataFrame(q).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
    print(pd.DataFrame(cal).round(4).to_string(index=False))
if __name__=='__main__':
    key=sys.argv[1]
    assert re.fullmatch('MT-[A-Za-z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    src=dest/'source';src.mkdir()
    for p in [Path(__file__),ROOT/'src/common.py',DATA/'select_miluv.py',*DATA.glob('*.selection.json')]:
        shutil.copyfile(p,src/p.name)
    dump(dest/'study.json',dict(credit='Shalaby, Ahmed, Dahdah, Cossette, Le Ny and Forbes. MILUV v1. CC BY 4.0.',
        doi='10.25452/figshare.plus.28386041.v1',devkit='https://github.com/decargroup/miluv/tree/399ad46f4e6e88c3c98b40aae33fe8e2c6719cff',
        config={f.name:sha(f) for f in DATA.glob('devkit-*') if f.suffix in ('.yaml','.csv')},
        selected=RUNS,history='strict left, inclusive right, 100Hz common logger interval',seed=None))
    run(dest)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',key,sha(dest/'manifest.json'))
