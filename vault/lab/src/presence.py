"""Single-room presence with two complete sessions and one brief negative control.
Dubal & Vispute 2026, 10.17632/zycty7ksky.1, CC BY 4.0. Only public scientific data.
"""
from air import *
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix
FILE=LIB/'zycty7ksky-1.zip'
HASH='0065711b4729c107cf6a33a7766df2b8d6069f61bd8154bb8822cc839e74bd0d'
CLASSES=['empty','present','moving']
def load():
    assert sha(FILE)==HASH
    with zipfile.ZipFile(FILE) as z:
        pick=lambda s:pd.read_csv(z.open(next(k for k in z.namelist() if k.endswith(s))))
        d=pick('merged_clean.csv')
        a=pick('merged.csv')
    assert a['len'].eq(0).all() and a.drop(columns='len').equals(d)
    assert d.receiver_id.nunique()==d.channel.nunique()==1 and d.local_timestamp.eq(0).all()
    p=pd.to_datetime(d.pc_time,format='ISO8601')
    assert p.is_monotonic_increasing and not p.duplicated().any()
    s=pd.factorize(d.session_id)[0]
    t=(p-p.groupby(s).transform('min')).dt.total_seconds()
    assert d.csi_data.str.count(',').eq(383).all()
    x=np.fromstring(','.join(q[1:-1] for q in d.csi_data),sep=',',dtype=np.float64).reshape(len(d),384)
    assert np.all(norm(x)>0)
    print('payload range',x.min(),x.max(),'rows outside int8',np.any((x>127)|(x<-128),axis=1).sum())
    return d[['label','interval_id','rssi']].assign(session=s+1,sec=t),x
def summaries(d,x):
    rows=[]
    for s,a in d.groupby('session'):
        t=a.sec.to_numpy()
        for i in range(int(t[-1])):
            b=a[(a.sec>=i)&(a.sec<i+1)]
            gap=np.max(np.diff(np.r_[i,b.sec,i+1]))
            label=b.label.iloc[0] if len(b) and b.label.nunique()==1 else 'mixed'
            row=dict(session=s,second=i,t_end=i+1,label=label,n=len(b),max_gap_ms=gap*1000,ready=(len(b)>=8 and gap<=.25),
                     segment=b.interval_id.iloc[0] if b.interval_id.nunique()==1 else -1)
            if row['ready']:
                y=x[b.index]
                gain=norm(y)
                u=y/gain[:,None]
                # No documented byte layout for this release. Use the full 384-dimensional vector.
                # Sign-invariant, scale-invariant features with no IQ or subcarrier assumption.
                h=np.abs(u)
                rms=np.linalg.norm(h-h.mean(0),axis=1)
                corr=np.abs(u[1:] * u[:-1]).sum(1)
                row.update(rssi=b.rssi.mean(),rssi_sd=b.rssi.std(ddof=0),gain=np.log(gain).mean(),
                    fluct=np.log(gain).std(),spread=float(norm(h.std(0))),
                    change=np.median(1-corr),tail=np.quantile(1-corr,.9),
                    concentration=np.median((h**4).sum(1)),rms90=np.quantile(rms,.9),rms50=np.median(rms),
                    **{f'a{k}':v for k,v in enumerate(h.mean(0))})
            rows.append(row)
    return pd.DataFrame(rows)
def events(a,truth):
    mask=(truth=='empty')&(a!='empty')
    sec=truth.index.to_numpy()
    return int((mask&~(np.r_[False,mask[:-1]]&(np.diff(sec,prepend=-2)==1))).sum())
def evaluate(g):
    configs=dict(schedule=['second'],packet_count=['n'],rssi=['rssi','rssi_sd'],dynamics=['fluct','spread','change','tail','concentration','rms90','rms50'],shape=[f'a{i}' for i in range(384)])
    groups=[];ledger=[]
    valid=g[g.ready&g.label.isin(CLASSES)]
    for k in [1,2]:
        fit=valid[valid.session==k]
        assert set(fit.label)==set(CLASSES)
        for name,cols in configs.items():
            if name=='schedule':
                alg=DecisionTreeClassifier(random_state=SEED)
            else:alg=tree()
            alg.fit(fit[cols],fit.label)
            for target in [3-k,3]:
                test=valid[valid.session==target].set_index('t_end',drop=False)
                pred=alg.predict(test[cols])
                m=confusion_matrix(test.label,pred,labels=CLASSES)
                row=dict(train=k,target=target,method=name,n=len(test),correct=int(np.trace(m)),accuracy=np.trace(m)/m.sum(),
                      false_episodes=events(pred,test.label))
                for i,key in enumerate(CLASSES):
                    row[key]=int(m[i].sum())
                    for j,q in enumerate(CLASSES):row[key+'_as_'+q]=m[i,j]
                row.update(fp=int(m[0,1:].sum()),fpr=m[0,1:].sum()/m[0].sum())
                if target!=3:
                    row.update(still_as_occupied=m[1,1:].sum()/m[1].sum(),move_as_occupied=m[2,1:].sum()/m[2].sum(),
                       macro=np.mean(m.diagonal()/m.sum(axis=1)),occupancy_ba=.5*(m[0,0]/m[0].sum()+m[1:,1:].sum()/m[1:].sum()))
                groups.append(row)
                ledger.append(test['session second label segment'.split()].assign(train=k,method=name,pred=pred))
    return pd.DataFrame(groups),pd.concat(ledger,ignore_index=True)
def run():
    r=folder('wifi')
    d,x=load()
    s=d.groupby(['session','interval_id','label']).sec.agg(['size','min','max']).reset_index()
    g=summaries(d,x)
    a,z=evaluate(g)
    for key,f in [('intervals',s),('bins',g),('decisions',z),('scores',a)]:
        f.to_csv(r/('presence-'+key+'.csv'),float_format='%.12g',index=False)
    print(g.groupby(['session','label']).ready.agg(['size','sum']))
    print(a.query("target!=3")[['train','method','n','correct','macro','fp','empty','false_episodes','still_as_occupied','move_as_occupied','occupancy_ba']].round(4).to_string(index=False))
    print('Empty-only third run',a.query("target==3")[['train','method','fp','empty']].to_string(index=False))
    dump(r/'presence.json',dict(doi='10.17632/zycty7ksky.1',sha256=HASH,source='Dubal and Vispute (2026), CC BY 4.0. Re-windowed, no receiver identifiers exported.',
         seed=SEED,session_lengths_s=d.groupby('session').sec.max().tolist(),
         units='Host elapsed seconds. All local timestamps zero. Mixed or ambiguous windows held from scoring, no imputation.',
         decision='All complete nonoverlapping seconds, at least 8 packets, max host gap 250 ms. A binary occupancy prediction pools the last two predicted classes.'))
if __name__=='__main__':run()
