"""A one-burst, positive-bias mixture update. No truth label enters the update.
Marginalize each scalar bias analytically, then match the first two moments before retraction.
"""
from scipy.special import log_ndtr,softmax
from clusters import *


# Symmetric prior over directions. Constant over time, deliberately ignores persistence.
MODELS=np.vstack([np.zeros(9),SITES,np.eye(9),np.ones(9)])
WEIGHT=np.array([.65]+[.20/6]*6+[.10/9]*9+[.05])
MU=.16
TAU=.09

def moments(Y,S,groups=MODELS,prior=WEIGHT,mu=MU,tau=TAU):
    """p(g,b|y). No-bias g=0 integrates to unity. b~N+(mu,tau^2)."""
    g=np.broadcast_to(groups.T,(len(S),len(groups.T),len(groups)))
    precision=np.linalg.solve(S,g)
    a=1/tau**2+(precision*g).sum(axis=1)
    j=mu/tau**2+(precision*Y[...,None]).sum(axis=1)
    z=j/np.sqrt(a)
    F=log_ndtr(z)
    logev=-.5*np.log(a*tau**2)+.5*(z*z-(mu/tau)**2)+F-log_ndtr(mu/tau)
    prob=softmax(np.log(prior)+logev,axis=1)
    mills=np.exp(-.5*z*z-.5*np.log(2*np.pi)-F)
    m=(z+mills)/np.sqrt(a)
    v=(1.-mills*(z+mills))/a
    if not np.isfinite(v).all() or np.min(v)<-1.e-11:raise ArithmeticError('Unstable tail')
    # Bias vector b*g. The zero-vector component contributes zero in both raw moments.
    bias=(prob*m)@groups
    raw2=(groups.T*(prob*(m**2+v))[:,None,:])@groups
    V=raw2-bias[:,:,None]*bias[:,None]
    return bias,V,prob

def mixture(x,m,scheme='mixture',oracle_bad=None,sd=SIG):
    H,y,S,_,nis,single=linear(x,m,sd)
    if scheme=='flat':
        # Ablation. Subtract the same mean but treat it as certain.
        bias,V,prob=moments(y,S)
        V=np.zeros_like(V)
    elif scheme=='no_face':
        groups=np.vstack([np.zeros(9),np.eye(9),np.ones(9)])
        bias,V,prob=moments(y,S,groups,np.array([.65]+[.30/9]*9+[.05]))
    else:
        if scheme!='mixture':raise ValueError(scheme)
        bias,V,prob=moments(y,S)
    P=x.root@tr(x.root)
    K=tr(np.linalg.solve(S,H@P))
    dx=mv(K,y-bias)
    T=np.eye(15)-K@H
    cov=T@P@tr(T)+K@(V+np.eye(9)*sd**2)@tr(K)
    root=np.linalg.cholesky((cov+tr(cov))*.5)
    return x._replace(root=root).plus(dx),np.zeros_like(y,dtype=bool),nis,single

def new_cases(n):
    """A new motion, direction and onset law. No parameter fits from these draws."""
    gen=np.random.default_rng(409618)
    zero=np.zeros((len(STEPS),n,9))
    result={k:zero.copy() for k in ('clear','sweeping','scattered','all','two','mixedsign')}
    for i in range(n):
        # A randomly moving window. Up to four adjacent corners. Random duration, one gap.
        start=gen.integers(0,7);stop=gen.integers(13,21)
        side=gen.integers(4)
        comb=gen.choice(9,size=4,replace=False)
        for k in range(start,stop):
            # Smooth, nonstationary peak. Half of the bursts are below typical 3 sigma rejection.
            strength=np.sin((k+1-start)/(stop-start+1)*np.pi)*.24
            extra=strength*(.80+.40*gen.random(9))
            group=np.flatnonzero(SITES[[0,3,1,2][(side+(k-start)//4)%4]])
            result['sweeping'][k,i,group]=extra[:4]
            result['scattered'][k,i,comb]=extra[:4]
            result['all'][k,i]=extra
            result['two'][k,i,group[:2]]=extra[:2]
            result['mixedsign'][k,i,group]=extra[:4]*np.array([1,-1,1,-1])
    return result

def run():
    out=folder('mixture')
    n=256
    source=896369
    vel=1.13
    truth,z=create('chain',n=n,root=source,rate=vel)
    init=prior(z)
    noisy=z.range_m[STEPS]
    path=(truth.p+truth.r@TIP)[150:350,None]
    bank=new_cases(n)
    np.savez_compressed(out/'trials.npz',unbiased_m=noisy,**bank)
    dump(out/'design.json',dict(source_seed=source,rate_factor=vel,disturbance_seed=409618,
        observations='Nine ranges in each 100 ms burst after a 50 ms delay. No fit on these trials.',
        input_mean_m=MU,input_width_m=TAU,candidates=MODELS,prior=WEIGHT,draws=n,
        timing='Use the same batch of independent draws. Correction plus five replayed IMU ticks, unisolated monotonic clock.',
        caveat='Moment matching assumes a fresh latent bias each burst. The imposed biases retain memory.'))
    tab=[];pairs=[];draws=[];replay_cost=[];pred=[]
    for kind,eps in bank.items():
        peaks={};ne={}
        for method in ('none','plain','hard','soft','burst','side','flat','no_face','mixture','oracle'):
            corr=mixture if method in ('flat','no_face','mixture') else correct
            x,y,reject,joint,scalar,t=sequence(init,z,noisy+eps,method,(eps!=0) if method=='oracle' else None,correction=corr)
            errors=1000*norm(y-path)
            p=errors.max(axis=0)
            e=endpoint(x,truth)
            peaks[method]=p;ne[method]=e
            # Capture marginal uncertainty, independent common time point.
            M=x.root@tr(x.root)
            assert np.isfinite(M).all() and np.linalg.eigvalsh(M).min()>0
            tab.append(dict(case=kind,method=method,median_mm=np.median(p),p95_mm=np.quantile(p,.95,method='inverted_cdf'),
                worst_mm=p.max(),passed=(p<=20).sum(),over100=(p>100).sum(),n=n,nees=e.mean(),
                ellipsoid95=(e<=chi2.ppf(.95,15)).mean(),at20=(errors<=20).mean(),min_eig=np.linalg.eigvalsh(M).min()))
            draws.append(pd.DataFrame(dict(case=kind,method=method,draw=np.arange(n),peak_mm=p,nees=e)))
            replay_cost.extend(dict(case=kind,method=method,batch_ms=ms,burst=i) for i,ms in enumerate(1.e3*t))
            if kind in ['sweeping','all','scattered'] and method in ('hard','side','mixture','oracle'):
                pred.append(pd.DataFrame(dict(case=kind,method=method,time_ms=np.arange(1500,3500,10),
                    p50_mm=np.median(errors,axis=1),p95_mm=np.percentile(errors,95,axis=1),first_draw=errors[:,0])))
            print(kind,method,*(round(float(v),3) for v in (np.median(p),np.max(p),e.mean())),flush=True)
        for ref in ('none','hard','soft','burst','side','flat','no_face','oracle'):
            pairs.append(dict(case=kind,reference=ref,**bootstrap(peaks['mixture'],peaks[ref])))
    table=pd.DataFrame(tab)
    for name,df in [('summary',table),('timing',pd.DataFrame(replay_cost)),('paired',pd.DataFrame(pairs)),
            ('draws',pd.concat(draws)),('envelope',pd.concat(pred))]:df.to_csv(out/(name+'.csv'),index=False)
    print(table.pivot(index='case',columns='method',values='median_mm').round(2))
if __name__=='__main__':run()
