"""Device-free motion as an envelope diagnostic, never a pose measurement.
Inputs are public office recordings. Split complete intervals chronologically per file.
"""
from wifi import *
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import balanced_accuracy_score,roc_auc_score,confusion_matrix
SEED=12701
def tree(offset=0):
    return ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,max_features='sqrt',
          random_state=SEED+offset,class_weight='balanced',n_jobs=1)
def split(d):
    count=d.groupby(['group','source','width_s']).block.transform('size')
    tr=(d.block+1)<=count*.55
    te=d.block>=count*.60
    assert not (te&tr).any()
    return d[tr&d.available].copy(),d[te].copy()
def upper(v):
    # No target tuning or interpolation. Exceed the empirical P99 of prefix empty windows.
    return float(np.quantile(v,.99,method='higher'))
def compare(test,score,cut):
    a=test.available.to_numpy()
    q=test.category.to_numpy()>0
    hit=(score>cut)&a
    fp=hit&(~q)
    t=test.block.to_numpy()
    episode=fp&~(np.r_[False,fp[:-1]]&(np.diff(t,prepend=-2)==1))
    e=sum((~q)&a);m=sum(q&a)
    w=float(test.width_s.iloc[0])
    f=sum(fp);p=sum(hit&q)
    s=dict(n=len(q),empty=sum(~q),motion=sum(q),empty_ok=e,motion_ok=m,fp=f,tp=p,
        missing=len(q)-e-m,fpr=f/e,recall=p/m,ba=.5*(1+p/m-f/e),
        fp_starts=sum(episode),false_per_min=sum(episode)*60/(e*w),
        longest_false_s=longest(fp)*w,missed_s=longest(~hit&q,test.source)*w,
        auc=roc_auc_score(q[a],score[a]),positive_per_slot=sum(hit)/len(q))
    return s,hit
def longest(b,src=None):
    run=best=0
    keys=[0]*len(b) if src is None else list(src)
    for i,k in enumerate(b):
        if i and keys[i]!=keys[i-1]:run=0
        run=run+1 if k else 0
        best=max(best,run)
    return best
def compare_zones(sample):
    # Distinct physical locations for corridor and through-wall tests. Never pool these labels.
    rows=[];conf=[]
    for w in LENGTHS:
        for train in GROUPS:
            for first in [1,2]:
                t=sample[(sample.width_s==w)&(sample.available)]
                a=t[(t.group==train)&(t.category==first)]
                model=tree(first).fit(a[FEATURES],a.zone)
                for test in [k for k in GROUPS if k[0]==train[0]]:
                    b=t[(t.group==test)&(t.category==3-first)]
                    assert not set(a.index)&set(b.index)
                    h=model.predict(b[FEATURES])
                    g=dict(width_s=w,train=train,target=test,train_action=first,test_action=3-first)
                    m=confusion_matrix(b.zone,h,labels=np.arange(1,6))
                    score=m.diagonal()/m.sum(1)
                    rows.append(dict(**g,n=len(b),total_train=len(a),correct=sum(h==b.zone),
                             macro=np.mean(score),minimum=np.min(score),maximum=np.max(score)))
                    for z in range(5):
                        conf.append(dict(**g,zone=z+1,**{f'predict_{i+1}':v for i,v in enumerate(m[z])}))
    return rows,conf
def score():
    root=folder('wifi')
    x=pd.read_csv(root/'features.csv')
    tr,te=split(x)
    stats=[];ledger=[];zones=[]
    models=['rssi_std','spread','ratio','tree','tree99']
    for w in LENGTHS:
        for key in GROUPS:
            a=tr[(tr.group==key)&(tr.width_s==w)]
            q=a.category.gt(0)
            model=tree().fit(a[FEATURES],q.astype(int))
            # Model threshold .5 is uncalibrated. Conservative variant uses a separate prefix validation block.
            empty=a[~q]
            fit=a[a.block<.70*a.groupby('source').block.transform('max')]
            cal=empty[empty.block>=.80*empty.block.max()]
            assert not set(fit.index)&set(cal.index)
            tight=tree().fit(fit[FEATURES],fit.category.gt(0).astype(int))
            bound=upper(tight.predict_proba(cal[FEATURES])[:,1])
            for target in GROUPS:
                b=te[(te.group==target)&(te.width_s==w)].sort_values(['source','block'])
                assert not set(a.index)&set(b.index)
                line=b['group source category zone width_s block time_s available'.split()].copy()
                line['train']=key
                for meth in models:
                    if meth in ['tree','tree99']:
                        z=np.full(len(b),np.nan)
                        alg,threshold=(model,.5) if meth=='tree' else (tight,bound)
                        z[b.available]=alg.predict_proba(b.loc[b.available,FEATURES])[:,1]
                    else:z=b[meth].to_numpy();threshold=upper(empty[meth])
                    scores,hit=compare(b,z,threshold)
                    g=dict(width_s=w,train=key,target=target,method=meth,threshold=threshold)
                    stats.append(dict(**g,**scores))
                    line[meth+'_raw']=z
                    line[meth+'_on']=hit.astype(int)
                    for i,d in line.groupby('zone'):
                        zones.append(dict(**g,zone=i,n=len(d),valid=sum(d.available),positive=sum(d[meth+'_on'])))
                ledger.append(line)
    sc,cm=compare_zones(x)
    d=pd.DataFrame(stats);all_windows=pd.concat(ledger,ignore_index=True)
    assert len(all_windows)==len(te)*4 and len(d)==240
    assert not all_windows.duplicated(['train','group','source','width_s','block']).any()
    for f,t in [('links',d),('decisions',all_windows),('regions',pd.DataFrame(zones)),('zone-transfer',pd.DataFrame(sc)),('zone-confusion',pd.DataFrame(cm))]:
        t.to_csv(root/(f+'.csv'),index=False,float_format='%.12g')
    dump(root/'air.json',dict(seed=SEED,n_estimators=128,train_end=.55,test_start=.6,features=FEATURES,
       calibration='Indicators exceed training-empty P99 using higher order statistic. Tree uses 0.5. tree99 fits first ~38.5%, calibrates final fifth of training empty.',
       zone='Train walk vs test walk+wave and reverse on whole separate files within link or across antenna, same floor plan.'))
    print(d[(d.width_s==1)&(d.train=='NB')][['target','method','threshold','empty_ok','fp','motion_ok','tp','ba','auc']].to_string(index=False))
    print(pd.DataFrame(sc).query('width_s==1')[['train','target','train_action','n','macro']].to_string(index=False))
if __name__=='__main__':score()
