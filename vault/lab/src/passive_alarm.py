"""One-second offline indicators from ESPARGOS-0007. No identity classifier or data collection.
All thresholds use a disjoint quiet calibration period, no fitted parameters from test slots.
"""
from planar import *
def extract(key,v):
    f=table_for(key)
    T=f.t.values
    src=f.tx.values
    s=np.floor(T).astype(int)
    elapsed=np.bincount(s)
    # At the end of each whole second, require all sources and at least one adjacent pair per source.
    n=len(elapsed)-1
    cov=np.zeros((n+1,4,4,4,4),np.complex128)
    count=np.zeros((n+1,4),int)
    prev=-np.ones(len(T),int)
    for i in range(4):
        where=np.flatnonzero(src==i)
        prev[where[1:]]=where[:-1]
    ok=(prev>=0)&(s[prev]==s)&(T-T[prev]<=.200)
    # Compare each channel with the preceding packet from the SAME source.
    # Under a common complex scalar c the normalized squared overlap is invariant.
    share=np.empty(len(T))
    change=np.full(len(T),np.nan)
    total=np.empty(len(T))
    prev_x=np.zeros((4,M),np.complex64)
    start=0
    for t,tx,p,r,h in usable_blocks(key):
        row=weighted(r,h)
        a=slice(start,start+len(t))
        assert np.array_equal(tx,src[a])
        power=np.sum(np.abs(row)**2,axis=-1,dtype=np.float64)
        total[a]=power
        z=covariances(row,tx,v)
        np.add.at(cov,(s[a],tx),z)
        np.add.at(count,(s[a],tx),1)
        share[a]=np.trace(z,axis1=-2,axis2=-1).real.sum(-1)/power
        for i in range(4):
            indx=np.flatnonzero(tx==i)
            if len(indx)==0:continue
            cur=row[indx]
            res=np.vstack([prev_x[i],cur[:-1]])
            prev_x[i]=cur[-1]
            corr=(cur*res.conj()).sum(-1,dtype=np.complex128)
            j=indx+start
            keep=ok[j]
            change[j[keep]]=1-np.abs(corr[keep])**2/(total[j[keep]]*total[prev[j[keep]]])
        start+=len(t)
    assert start==len(f) and (np.isfinite(change)==ok).all()
    assert np.nanmin(change)>=-1e-5 and np.all((share>0)&(share<1.00001))
    g=pd.DataFrame(dict(sec=s,tx=src,share=share,change=change,db=f.rssi_db))
    a=g.groupby(['sec','tx']).agg(share=('share','median'),change=('change','median'),db=('db','std'),
       links=('change','size'),pairs=('change','count')).reset_index()
    d=a.groupby('sec').agg(residual=('share','median'),decorrelation=('change','median'),
       rssi_sd=('db','median'),n_tx=('tx','size'),min_pairs=('pairs','min'),packets=('links','sum')).reindex(range(n))
    d.index.name='sec'
    d['key']=key
    d['all_tx']=(count[:n]>0).all(1)
    d['eligible']=d.all_tx&(d.min_pairs>=1)
    d['split']='test'
    if key=='empty':
        d['split']='unused'
        d.loc[30:89,'split']='clutter'
        d.loc[120:479,'split']='threshold'
        if n>560:d.loc[500:n-31,'split']='test'
        # Stress-test a solver with no null class. Are there plausible coordinates when nobody is present?
        vmask=(d.all_tx&(d.split=='test')).to_numpy()
        R=(cov[:n][vmask]/count[:n][vmask,...,None,None,None]).sum(1)
        q=beam(front(R))
        d.loc[vmask,['ungated_x','ungated_y']]=q
    return d.reset_index()
def scores(d):
    summaries=[]
    for metric in ['decorrelation','residual','rssi_sd']:
        calibrate=d.query("split=='threshold' & eligible")
        assert len(calibrate)>300
        thr=calibrate[metric].quantile(.99,interpolation='higher')
        d[metric+'_alarm']=d.eligible&(d[metric]>thr)
        for k,g in d.query("split=='test'").groupby('key'):
            ok=g.eligible
            y=g[metric+'_alarm'].values
            j=np.flatnonzero(np.diff(np.r_[0,y,0]))
            positive=g[ok][metric]
            episodes=(j[1::2]-j[::2])
            summaries.append(dict(metric=metric,key=k,threshold=thr,training_n=len(calibrate),seconds=len(g),
                valid=ok.sum(),discarded=(~ok).sum(),alarms=y.sum(),episodes=len(episodes),
                longest=episodes.max(initial=0),rate_all=y.mean(),rate_valid=y[ok].mean(),
                median=positive.median(),p95=positive.quantile(.95),p99=positive.quantile(.99)))
    return pd.DataFrame(summaries)
def run(keys):
    v=cross_basis('empty')
    allrows=[]
    for key in keys or ['empty','nw','sw','circle','walk','still','robot']:
        print('extract',key,flush=True)
        allrows.append(extract(key,v))
    data=pd.concat(allrows,ignore_index=True)
    summary=scores(data)
    for name,df in [('quiet-slots',data),('quiet',summary)]:
        df.to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
    a=data.query("key=='empty' and split=='test' and all_tx")
    print('unconditional fixes in quiet file',len(a))
    print(a[['ungated_x','ungated_y']].quantile([0,.05,.5,.95,1]))
    print(summary[['metric','key','seconds','valid','alarms','episodes','longest','rate_all','threshold','median']].round(6).to_string(index=False))
    dump(OUT/'quiet.json',dict(source=DOI,fit_s=[30,90],threshold_s=[120,480],score_empty_s=[500,int(a.sec.max())+1],
        threshold='strictly above empirical upper P99 (higher) per 1 s metric. All four sources, consecutive same-source interval <=200 ms within bin.',
        interpretation='Separate recordings and specific scattering targets. Empty is a temporal holdout in the same recording. No optical obstruction labels.'))
if __name__=='__main__':run(sys.argv[1:])
