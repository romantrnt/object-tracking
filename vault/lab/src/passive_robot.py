"""Apply a frozen human calibration to a non-human drive. Is the return specific to people?"""
from passive_alarm import *
from passive_age import elapsed
def target():
    v=cross_basis('nw')
    f=table_for('robot')
    g,pairs=bins(f,1)
    cov=[]
    for t,s,p,r,h in usable_blocks('robot'):
        cov.append(covariances(weighted(r,h),s,v))
    C=np.concatenate(cov)
    assert len(C)==len(f)
    B=front(reduce_groups(f,C,pairs))
    last=g.loc[g.usable,['x','y']].values
    records=[]
    for h in [PANE,round(f.z.iloc[0],1)]:
        q=beam(B,height=h)
        y=g.copy()
        y['assumed_z']=h
        y.loc[g.usable,['x_est','y_est']]=q
        y.loc[g.usable,'error']=norm(q-last)
        records.append(y)
        print('robot plane',h,'evaluated',len(q),'of',len(g),'median',y.error.median(),'P95',y.error.quantile(.95))
    pd.concat(records,ignore_index=True).to_csv(OUT/'robot-circle.csv',index=False,float_format='%.12g')
    info=get(OUT/'starts.json')
    info['delta_s']=elapsed()
    dump(OUT/'starts.json',info)
def persistence(f):
    out=[]
    for key,g in f.query("split=='test'").groupby('key'):
        for metric in ['residual','decorrelation','rssi_sd']:
            y=g[metric+'_alarm'].to_numpy()
            for k in [1,2,3]:
                valid=g.eligible.rolling(k).sum().eq(k)
                positive=pd.Series(y).rolling(k).sum().eq(k)
                runs=np.flatnonzero(np.diff(np.r_[0,positive,0]))
                out.append(dict(key=key,metric=metric,seconds=len(g),consecutive=k,
                  eligible=int(valid.sum()),positive=int(positive.sum()),fraction=positive.mean(),
                  episodes=len(runs)//2,longest=np.diff(runs)[::2].max(initial=0)))
    a=pd.DataFrame(out)
    a.to_csv(OUT/'persistence.csv',index=False,float_format='%.12g')
    print(a.query("metric=='decorrelation' and consecutive<=2").round(4).to_string(index=False))
def add_recording():
    ledger=OUT/'quiet-slots.csv'
    q=pd.read_csv(ledger)
    d=extract('robot',cross_basis('empty'))
    f=pd.concat([q[q.key!='robot'],d],ignore_index=True)
    # Thresholding the original data in full precision is the canonical path.
    # For a separately acquired addition require identical decisions on every earlier slot.
    p=scores(f)
    for k in ['residual_alarm','decorrelation_alarm','rssi_sd_alarm']:
        assert np.array_equal(f.loc[f.key!='robot',k],q.loc[q.key!='robot',k])
    f.to_csv(ledger,index=False,float_format='%.12g')
    p.to_csv(OUT/'quiet.csv',index=False,float_format='%.12g')
if __name__=='__main__':
    if '--append' in sys.argv:add_recording()
    target()
    persistence(pd.read_csv(OUT/'quiet-slots.csv'))
