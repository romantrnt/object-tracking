"""Three-point datum and geometry transfer on independent external tip pickups."""
from fixture import *
from itertools import combinations
from collections import defaultdict
NBOOT=5000
seed=160907
ref=[0,1,2]
alltest=list(range(3,39))
held=[3+9*g+i for g in range(4) for i in (1,3,5,7)]
pool=sorted(set(alltest)-set(held))
def expect(q,c,t):
    """Target RMS in units of error SD per coordinate on one side, point errors independent."""
    x=q[list(c)]
    y=q[t]-x.mean(0)
    r=x-x.mean(0);inertia=np.eye(3)*np.sum(r*r)-r.T@r
    s=np.linalg.eigvalsh(inertia)
    if s[0]<1e-7:return np.inf
    v=np.linalg.inv(inertia)
    mse=3/len(c)+np.sum(y*y,axis=1)*np.trace(v)-np.sum((y@v)*y,axis=1)
    return float(np.sqrt(np.mean(mse)))
def geometry(q):
    candidates=sorted((expect(q,c,held),c) for c in combinations(pool,4))
    full=[(s,c) for s,c in candidates if np.isfinite(s)]
    compact=full[-1][1];spread=full[0][1];more=list(spread)
    while len(more)<8:
        more.append(min(sorted(set(pool)-set(more)),key=lambda i:expect(q,more+[i],held)))
    design={'directed3':ref,'rigid3':ref,'compact4':list(compact),'spread4':list(spread),'spread8':more,'all20':pool}
    return design,full
def bootstrap(info):
    strata=defaultdict(list)
    for index,row in enumerate(info):strata[(row['operator'],row['angle_deg'],row['distance'])].append(index)
    rng=np.random.default_rng(seed)
    assert len(strata)==12 and all(len(x)==5 for x in strata.values())
    return np.hstack([rng.choice(strata[key],size=(NBOOT,5),replace=True) for key in sorted(strata)])
def score(info,obs,tested,part,lines,rows,pairs,diag,plan,seats):
    for system in ('HoloLens','RealSense'):
        ix=[i for i,z in enumerate(info) if z['system']==system]
        subset=[info[i] for i in ix];bs=bootstrap(subset)
        rr={}
        for name,e0 in tested.items():
            fit=plan[name]
            t=e0[ix][:,seats,:];f=e0[ix][:,fit,:]
            assert set(fit).isdisjoint(seats)
            per=np.mean(np.sum(t*t,axis=2),axis=1)
            fit_per=np.mean(np.sum(f*f,axis=2),axis=1)
            rr[name]=per
            lo,hi=np.percentile(np.sqrt(per[bs].mean(1)),[2.5,97.5])
            cor=np.corrcoef(np.sqrt(per),np.sqrt(fit_per))[0,1]
            rows.append(dict(system=system,panel=part,method=name,controls=len(fit),fit_rms=np.sqrt(fit_per.mean()),
                 **stats(t),rms_low=lo,rms_high=hi,fit_test_corr=cor))
            for k,run in enumerate(subset):
                lines.append(dict(**run,panel=part,method=name,fit_rms=np.sqrt(fit_per[k]),**stats(t[k])))
            for o in (1,2,3):
                sub=np.array([r['operator']==o for r in subset])
                diag.append(dict(system=system,panel=part,method=name,operator=o,**stats(t[sub])))
        for b,a in [('rigid3','directed3'),('spread4','compact4'),('spread4','rigid3'),('spread8','spread4'),('all20','spread8')]:
            if a not in rr or b not in rr:continue
            one=rr[a];two=rr[b]
            delta=np.sqrt(two[bs].mean(1))-np.sqrt(one[bs].mean(1))
            diff=np.sqrt(two.mean())-np.sqrt(one.mean())
            lo,hi=np.percentile(delta,[2.5,97.5])
            pairs.append(dict(system=system,panel=part,before=a,after=b,changed_rms=diff,low=lo,high=hi,improved=int((two<one).sum()),total=len(one)))
            print(system,part,a,b,'RMS change',*[round(v,3) for v in (diff,lo,hi)],int((two<one).sum()),len(one))
def run(name):
    q,x,info=batches()
    design,full=geometry(q)
    folder=begin(name,seed=seed,bootstrap=NBOOT,scope='whole-run resampling within operator, angle, distance and setup',
        controls={key:[i-2 if i>2 else 'L'+str(i+1) for i in ids] for key,ids in design.items()},
        held=[i-2 for i in held],pool=[i-2 for i in pool],coordinates='mm in qualification frame after per-file rigid alignment')
    table(folder/'geometry.csv',[dict(rank=i+1,expected=val,a=c[0]-2,b=c[1]-2,c=c[2]-2,d=c[3]-2) for i,(val,c) in enumerate(full)])
    table(folder/'plans.csv',[dict(method=name,expected=expect(q,ids,held) if name!='directed3' else '',
        baseline_mm=max(norm(q[i]-q[j]) for i,j in combinations(ids,2)),
        condition=np.linalg.cond((lambda f:np.eye(3)*np.sum(f*f)-f.T@f)(q[ids]-q[ids].mean(0)))) for name,ids in design.items()])
    print('candidate sets',len(full),'of',len(list(combinations(pool,4))),'SE multipliers',full[0],full[-1])
    truth=local(q)
    d0=local(x)-truth
    # Express the difference in the qualification frame for direct component checks.
    B=np.linalg.lstsq(truth-truth.mean(0),q-q.mean(0),rcond=None)[0]
    assert np.allclose(B@B.T,np.eye(3)) and np.linalg.det(B)>.999999
    tests={'directed3':d0@B}
    checks=[];raw=[]
    for k,c in design.items():
        if k=='directed3':continue
        assert set(c).isdisjoint(held)
        p=fit(x,q,c)
        dif=max(check_fit(a,q,c,b) for a,b in zip(x,p))
        # No tested pickup enters the estimator. Perturb every holdout independently.
        mutated=x.copy();mutated[:,held]+=[73,-21,202]
        other=fit(mutated,q,c)
        assert np.allclose(p[:,c],other[:,c],rtol=0,atol=1e-11)
        checks.append({'method':k,'max_quaternion_disagreement_mm':dif})
        tests[k]=p-q
    assert np.all(norm(tests['rigid3'][:,ref],axis=(1,2))<=norm(tests['directed3'][:,ref],axis=(1,2))+1e-10)
    for k in tests:
        for i,row in enumerate(info):
            for j in alltest if k in ['directed3','rigid3'] else held:
                e=tests[k][i,j]
                raw.append(dict(**row,method=k,point=j-2,common16=int(j in held),dx=e[0],dy=e[1],dz=e[2],d=norm(e)))
    table(folder/'errors.csv',raw)
    lines=[];rows=[];pairs=[];diag=[]
    score(info,x,{k:v for k,v in tests.items() if k in ('directed3','rigid3')},'full36',lines,rows,pairs,diag,design,alltest)
    score(info,x,tests,'same16',lines,rows,pairs,diag,design,held)
    for k,arr in [('summary',rows),('paired',pairs),('runs',lines),('operators',diag),('solver',checks)]:table(folder/(k+'.csv'),arr)
    finish(folder)
if __name__=='__main__':run(sys.argv[1])
