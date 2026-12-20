"""Transfer diagnostics on measured channels. No positional labels or paired optical loss."""
from trial_transfer import *
import esp
def controls(r):
    a=pd.read_csv(r/'c3-audit.csv')
    assert a.suffix.all() and a.ten.eq(a.duplicate_packets>0).all()
    assert a.duration_s.notna().all() and a.matrix_max_abs.max()<1e-10
    x=pd.read_csv(r/'c3-prefix.csv')
    n=int(a.unique.min())
    assert n==741 and set(a[a.excluded].case)==set(a[a.first100.duplicated(keep=False)].case)
    take=set(x.case)
    assert len(take)==2236
    # Shortest measured prefix is long enough for a second, length-controlled fit.
    ctl=[]
    for s,p,c,k,tag,y,bid in esp.records():
        if tag in take:ctl.append(dict(case=tag,site=s,person=p,code=c,trial=k,**esp.features(y[:n])))
    pd.DataFrame(ctl).to_csv(r/'c3-fixed.csv',index=False,float_format='%.12g')
    original=pd.read_csv(r/'transfer-decisions.csv').query("split=='joint' & model=='change'")[['case','hit','prediction']]
    data=[]
    for name,u in [('unique',x),('fixed',pd.read_csv(r/'c3-fixed.csv'))]:
        for k,f,it,ie in folds(u):
            if k!='joint':continue
            cols=[f'd{i}' for i in range(80)]
            test=u[ie]
            model=tree().fit(u.loc[it,cols],u.code[it])
            p=model.predict(test[cols])
            data.append(test['case site person code trial'.split()].assign(condition=name,pred=p,correct=p==test.code))
    t=pd.concat(data).merge(original,on='case',validate='many_to_one').merge(a[['case','mat_repeat']],on='case',validate='many_to_one')
    assert len(t)==4472
    t['repeat']=t.mat_repeat.gt(0)
    t.to_csv(r/'c3-sensitivity.csv',index=False)
    print(t.groupby(['condition','repeat'])[['hit','correct']].agg(['size','sum','mean']).round(4).to_string())
def domain(r):
    s=pd.read_csv(r/'features.csv')
    d=pd.read_csv(r/'c3-unique.csv')
    a,b=split(s[s.width_s.eq(1)])
    tab=[];local=[]
    for k in GROUPS:
        q=a[a.group==k]
        clf=tree().fit(q[FEATURES],q.category.gt(0).astype(int))
        cut=upper(q[q.category==0].ratio)
        rows=d['case site person code trial time_s available'.split()].copy()
        rows['train']=k
        rows['threshold']=cut
        rows['ratio']=d.ratio
        rows['ratio_on']=d.available&(d.ratio>cut)
        rows.loc[d.available,'vote']=clf.predict_proba(d.loc[d.available,FEATURES])[:,1]
        rows['tree_on']=d.available&(rows.vote>.5)
        tab.append(rows)
        for target in GROUPS:
            if target==k:continue
            test=b[b.group==target].sort_values(['source','block'])
            # Modest adaptation: the first 120 complete empty seconds at target, before all test windows.
            cal=a[(a.group==target)&(a.category==0)&(a.block<120)]
            assert len(cal)>=119
            for method in ['tree','ratio']:
                score=np.full(len(test),np.nan)
                if method=='tree':
                    thresh=upper(clf.predict_proba(cal[FEATURES])[:,1])
                    assert not set(q.index)&set(cal.index) and not set(cal.index)&set(test.index)
                    score[test.available]=clf.predict_proba(test.loc[test.available,FEATURES])[:,1]
                else:thresh=upper(cal.ratio);score=test.ratio.to_numpy()
                for how,th in [('source',.5 if method=='tree' else cut),('local',thresh)]:
                    counts,hit=compare(test,score,th)
                    local.append(dict(train=k,target=target,method=method,condition=how,threshold=th,n_cal=len(cal) if how=='local' else 0,**counts))
    ans=pd.concat(tab,ignore_index=True)
    assert len(ans)==4*len(d)
    ans.to_csv(r/'c3-decisions.csv',index=False,float_format='%.12g')
    y=ans[ans.available].groupby(['train','case','person','site','code'])[['ratio_on','tree_on']].mean().reset_index()
    assert len(y)==4*2236
    y.to_csv(r/'c3-clips.csv',index=False,float_format='%.12g')
    p=pd.DataFrame(local)
    p.to_csv(r/'air-calibration.csv',index=False,float_format='%.12g')
    print(y.groupby('train')[['tree_on','ratio_on']].mean().round(4))
    print(p.groupby(['method','condition'])[['fpr','recall','ba']].mean().round(4))
    print('target site, fraction of valid seconds marked, equal weight per clip')
    print(y.groupby(['train','site'])[['tree_on','ratio_on']].mean().round(4).to_string())
    dump(r/'cross-chip.json',dict(seed=SEED,source='Wallhack S3 per-link early 55%, fixed 1 s, threshold as links.csv or P99 calibration on first 120 s target empty, held-out suffix preserved',
         target='ESP-Fi C3 action-only. Report flag fraction among available complete seconds, one vote per clip. No empty baseline in this corpus.',
         axis='Receiver microsecond clock, observed packet index lags. Independent channel layouts and different workloads.'))
if __name__=='__main__':
    r=folder('wifi')
    domain(r)
    controls(r)
