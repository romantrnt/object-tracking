"""All 4,845 candidate quadruples. Fixed evaluation seats and operator-held-out planning tests."""
from fixture import *
from register import geometry,held,pool,bootstrap
from scipy.stats import spearmanr
def run(name):
    q,x,info=batches();plans,full=geometry(q)
    m=begin(name,panels='same16',selection='geometry independent of measurements. Fit or validation residuals only when explicitly named.',
        source='additional exploratory comparison after observing extremes in TF-001',seed=160907,bootstrap=5000)
    E=[];F=[];W=[];G=[];T=[]
    for mult,c in full:
        f=fit(x,q,c)-q
        e=np.sum(f[:,held]**2,axis=2)
        g=np.sum(f[:,list(c)]**2,axis=2)
        E.append(e.mean(1));F.append(g.mean(1));W.append(np.sqrt(e.max(1)));T.append((e>400).sum(axis=1))
        G.append(mult)
    E,F,W,T,G=map(np.asarray,[E,F,W,T,G])
    ops=np.array([t['operator'] for t in info]);syst=np.array([t['system'] for t in info])
    desc=[];score=[];picks=[];bands=[];stats_rows=[];allsets=[]
    for sys in ['HoloLens','RealSense']:
        here=np.where(syst==sys)[0];bs=bootstrap([info[k] for k in here])
        rms=np.sqrt(E[:,here].mean(axis=1));fre=np.sqrt(F[:,here].mean(axis=1))
        print(sys,'RMS median',np.median(rms),'range',min(rms),max(rms),'design rank',int(np.sum(rms<rms[0]))+1)
        for tag,val in [('predicted',G),('fit residual',fre)]:
            rho=float(spearmanr(val,rms).statistic)
            stats_rows.append(dict(system=sys,score=tag,rho=rho,sets=len(E),geometry_rank=int(np.sum(rms<rms[0]))+1,
                 empirical_min=np.min(rms),empirical_max=np.max(rms),median=np.median(rms),p90=np.percentile(rms,90)))
        for k,group in enumerate(np.array_split(np.arange(len(G)),10),1):
            bands.append(dict(system=sys,bin=k,low=G[group[0]],high=G[group[-1]],n=len(group),
                mean_squared=E[group][:,here].mean(),rms_low=np.percentile(rms[group],10),
                median=np.median(rms[group]),rms_high=np.percentile(rms[group],90),
                fit=np.median(fre[group]),pct_above20=T[group][:,here].sum()/(len(group)*60*16)*100))
        for i,(s,c) in enumerate(full):
            allsets.append(dict(system=sys,index=i+1,ids=' '.join(str(j-2) for j in c),predicted=s,fit=fre[i],test=rms[i],
                 shorter_than_20=int((W[i,here]<=20).sum()),above20=int(T[i,here].sum())))
        choices={'geometry':np.zeros(60,dtype=int),'median_geometry':np.full(60,len(full)//2,dtype=int),
           'smallest_fit_now':F[:,here].argmin(0),'largest_predicted':np.full(60,len(E)-1,dtype=int),
           'trained_targets':np.zeros(60,dtype=int),'transfer_targets':np.zeros(60,dtype=int),
           'trained_residuals':np.zeros(60,dtype=int)}
        for o in (1,2,3):
            test=(ops[here]==o)
            train=np.where((ops!=o)&(syst==sys))[0];other=np.where((ops!=o)&(syst!=sys))[0]
            assert len(test.nonzero()[0])==20 and not set(here[test])&set(train) and len(train)==len(other)==40
            for nm,tid,Y in [('trained_targets',train,E),('transfer_targets',other,E),('trained_residuals',train,F)]:
                k=Y[:,tid].mean(axis=1).argmin()
                choices[nm][test]=k
                picks.append(dict(system=sys,held_operator=o,strategy=nm,train_runs=len(tid),rank=int(k+1),
                    points=' '.join(str(j-2) for j in full[k][1]),training_rms=np.sqrt(Y[k,tid].mean()),
                    test_rms=np.sqrt(E[k,here[test]].mean())))
        base_rms=np.sqrt(E[0,here].mean())
        for strategy,ix in choices.items():
            per=E[ix,here];d=np.sqrt(per[bs].mean(axis=1))-np.sqrt(E[0,here][bs].mean(axis=1))
            score.append(dict(system=sys,policy=strategy,sets=len(set(ix)),fit=np.sqrt(F[ix,here].mean()),test=np.sqrt(per.mean()),
                 change=np.sqrt(per.mean())-base_rms,change_low=np.quantile(d,.025),change_high=np.quantile(d,.975),
                 runs_beating_geometry=int((per<E[0,here]).sum()),peak=W[ix,here].max(),above20=int(T[ix,here].sum()),n=960))
            for j,idx in enumerate(here):
                desc.append(dict(**info[idx],policy=strategy,choice=int(ix[j]+1),fit=np.sqrt(F[ix[j],idx]),test=np.sqrt(per[j])))
            print(sys,strategy,round(score[-1]['test'],3),score[-1]['above20'])
    for n,z in [('sets',allsets),('summary',stats_rows),('strategies',score),('folds',picks),('bins',bands),('decisions',desc)]:table(m/(n+'.csv'),z)
    finish(m)
if __name__=='__main__':run(sys.argv[1])
