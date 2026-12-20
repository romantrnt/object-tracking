"""Fresh geometry and multiplicity tests for the face detector. No parameter retuning."""
from clusters import *
from scipy.stats import binomtest
def cases(n):
    rng=np.random.default_rng(267729)
    u=rng.random(n)<.45
    for_face={}
    # Four co-affected links. Station IDs and co-occurrence change, the amplitudes stay paired.
    for title in ['south','diagonal','moving','pair','all']:
        for_face[title]=np.zeros((20,n,9))
    for i in range(20):
        if i:u=rng.random(n)<np.where(u,.78,.18)
        offset=(.07+rng.exponential(.075,size=(n,1))+rng.exponential(.015,size=(n,9)))*u[:,None]
        for name,group in [('south',[0,1,4,5]),('diagonal',[0,2,5,7]),
                ('moving',np.flatnonzero(SITES[[0,3,1,2][i//5]])),('pair',[0,5]),('all',np.arange(9))]:
            for_face[name][i][:,group]=offset[:,:len(group)]
    return for_face
def run():
    out=folder('clusters')
    n=192
    truth,z=create('chain',n,root=307057)
    s=prior(z)
    target=(truth.p+truth.r@TIP)[150:350,None]
    obs=z.range_m[STEPS]
    stress=cases(n)
    np.savez_compressed(out/'holdout-inputs.npz',ranges_m=obs,**stress)
    dump(out/'holdout.json',dict(sensor=307057,intervention=267729,n=n,
        groups_1based={'south':[1,2,5,6],'diagonal':[1,3,6,8],'moving':'west, north, east, south, switching every five radio epochs',
        'pair':[1,6],'all':list(range(1,10))},notes='All affected groups receive the same positive process on each trial. Compare policies within a row. No thresholds changed.'))
    result=[];draws=[]
    for kind,delta in stress.items():
        for method in ('hard','soft','side','burst','oracle'):
            bad=delta>0
            x,y,R,J,A,t=sequence(s,z,obs+delta,method,bad if method=='oracle' else None)
            p=1000*norm(y-target).max(0)
            e=endpoint(x,truth)
            if method=='hard':ref=p
            result.append(dict(case=kind,method=method,p50=np.median(p),p95=np.quantile(p,.95,method='inverted_cdf'),
                worst=p.max(),passes=(p<=20).sum(),n=n,mean_nees=e.mean(),cover=(e<=chi2.ppf(.95,15)).mean(),
                rejected_good=100*R[~bad].mean(),used_bad=100*(~R[bad]).mean(),**bootstrap(p,ref)))
            draws.append(pd.DataFrame(dict(case=kind,method=method,draw=np.arange(n),peak_mm=p,nees=e)))
            print(kind,method,round(float(np.median(p)),2),flush=True)
    a=pd.DataFrame(result)
    a.to_csv(out/'holdout.csv',index=False)
    pd.concat(draws).to_csv(out/'holdout-draws.csv',index=False)
    compare(out)
    print(a.query('method=="side" or method=="hard"').round(3).to_string(index=False))

def compare(out):
    # Paired descriptors. Intervals conditional on shuffled histories need extra care.
    c=pd.read_csv(out/'draws.csv')
    records=[]
    for case in ['clear','joint','shuffled']:
        def sample(name):return c.loc[(c['case']==case)&(c['method']==name)].sort_values('draw').peak_mm.to_numpy()
        for name,ref in [('side','hard'),('side','soft'),('burst','hard'),('reverse','hard'),('soft','hard')]:
            peak=sample(name);base=sample(ref)
            wins=(peak<base).sum()
            q=binomtest(int(wins),len(peak)).proportion_ci(.95)
            records.append(dict(case=case,test=name,reference=ref,ties=(peak==base).sum(),win_l=q.low,win_h=q.high,**bootstrap(peak,base)))
    pd.DataFrame(records).to_csv(out/'vs-hard.csv',index=False)
if __name__=='__main__':run()
