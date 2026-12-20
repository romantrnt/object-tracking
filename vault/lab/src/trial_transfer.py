"""Which trial codes survive a change in site, participant or both?
Static channel vs fluctuation controls. Both members of every duplicate are excluded.
"""
from air import *
def folds(d):
    for a in range(5):
        test=d.trial.sub(1).mod(5)==a
        yield 'repetition',a+1,~test,test
    for s in range(1,5):
        m=d.site.eq(s)
        yield 'site',s,~m,m
    for p in range(1,9):
        m=d.person.eq(p)
        yield 'person',p,~m,m
    for s in range(1,5):
        for p in range(1,9):
            a,b=d.site.eq(s),d.person.eq(p)
            yield 'joint',10*s+p,~(a|b),a&b
def analyse():
    r=folder('wifi')
    info=pd.read_csv(r/'trials.csv')
    x=pd.read_csv(r/'trial-features.csv').merge(info[['case','digest']],on='case',validate='one_to_one')
    bad=x.digest.duplicated(keep=False)
    x[bad][['case','digest']].to_csv(r/'excluded.csv',index=False)
    x=x[~bad].copy()
    assert len(x)==2236 and x.digest.nunique()==len(x)
    sets={'level':['level']+[f'a{i}' for i in range(52)],'change':[f'd{i}' for i in range(80)]}
    ledger=[];groups=[]
    for k,f,it,ie in folds(x):
        a=x[it];b=x[ie]
        assert not set(a.digest)&set(b.digest)
        if k in ('joint','person'):assert not set(a.person)&set(b.person)
        if k in ('joint','site'):assert not set(a.site)&set(b.site)
        for meth,cols in sets.items():
            alg=tree().fit(a[cols],a.code)
            p=alg.predict_proba(b[cols])
            assert list(alg.classes_)==list(range(1,8))
            h=alg.classes_[np.argmax(p,axis=1)]
            g=b['case site person code trial'.split()].assign(split=k,fold=f,model=meth,prediction=h,
                    score=p.max(1),hit=h==b.code,training=len(a))
            ledger.append(g)
            groups.append(dict(split=k,fold=f,model=meth,train=len(a),test=len(b),correct=g.hit.sum(),
                accuracy=g.hit.mean(),macro=balanced_accuracy_score(b.code,h)))
        print(k,f,len(a),len(b),flush=True)
    z=pd.concat(ledger,ignore_index=True)
    assert len(z)==len(x)*8 and not z.duplicated(['split','case','model']).any()
    z.to_csv(r/'transfer-decisions.csv',index=False,float_format='%.12g')
    g=pd.DataFrame(groups)
    g.to_csv(r/'transfer-folds.csv',index=False,float_format='%.12g')
    rows=[];cc=[];cells=[]
    for k,b in z.groupby(['split']):
        k=k[0]
        wide=b.pivot(index=['site','person','case'],columns='model',values='hit').astype(float).reset_index()
        t=wide.groupby(['site','person'])[['level','change']].mean()
        assert len(t)==32
        # Crossed two-way pigeonhole bootstrap over sites and participant IDs.
        # Descriptive sensitivity of fixed predictions, no iid assumption on clips and no model refit.
        gen=np.random.default_rng(SEED)
        si=gen.integers(0,4,(10000,4))
        pi=gen.integers(0,8,(10000,8))
        def boot(v):
            return v.to_numpy().reshape(4,8)[si[:,:,None],pi[:,None,:]].mean((1,2))
        for mod in ['level','change','difference']:
            if mod=='difference':acc=t.change-t.level;val=wide.change-wide.level
            else:acc=t[mod];val=wide[mod]
            lo,hi=np.quantile(boot(acc),[.025,.975])
            gf=g[(g.split==k)&(g.model==mod)]
            score=dict(split=k,model=mod,n=len(wide),sum_hit=int(val.sum()),micro=val.mean(),equal_cell=acc.mean(),
                     lo=lo,hi=hi,best_fold=gf.accuracy.max(),worst_fold=gf.accuracy.min())
            rows.append(score)
            if mod=='difference':continue
            sel=b[b.model==mod]
            mat=confusion_matrix(sel.code,sel.prediction,labels=np.arange(1,8))
            for i,row in enumerate(mat):
                cc.append(dict(split=k,model=mod,code=i+1,**{str(j+1):n for j,n in enumerate(row)}))
        cells.append(t.assign(split=k).reset_index())
    d=pd.DataFrame(rows)
    for name,data in [('transfer',d),('transfer-cells',pd.concat(cells)),('transfer-confusion',pd.DataFrame(cc))]:
        data.to_csv(r/(name+'.csv'),index=False,float_format='%.12g')
    print(d.round(4).to_string(index=False))
    dump(r/'trials.json',dict(seed=SEED,n_estimators=128,inputs=sets,
        split='Repetition modulo 5, site, participant, or both held out. All four duplicated rows removed before splitting.',
        interval='10000 crossed draws of 4 sites and 8 people with replacement. Equal weight per cell. Sensitivity summary conditional on fixed predictions.'))
if __name__=='__main__':analyse()
