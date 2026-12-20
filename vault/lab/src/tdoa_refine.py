"""Check the optimization floor before interpreting a radio error as a sensor limit.
An independent robust least-squares check uses the exact Cauchy residual transform.
"""
from tdoa_windows import *

def evalstep(x,t,i,j,a,y,valid,robust,need_j=True):
    s=x[:,None,:3]+t*x[:,None,3:]
    if need_j:
        d,J=direction(a,i,j,s)
    else:
        d=norm(s-a[j])-norm(s-a[i])
    y0=(y-d)*valid
    rho=np.log1p((y0/SCALE)**2) if robust else (y0/SCALE)**2
    cost=(rho.sum(1)+np.sum(x[:,3:]**2,1)/VSIG**2)/2
    if not need_j:return cost
    H=np.concatenate([J,J*t],axis=2)
    weight=valid/(1+(y0/SCALE)**2) if robust else valid
    A=tr(H)*weight[:,None]
    prior=np.diag([0.]*3+[SCALE**2/VSIG**2]*3)
    lhs=A@H+prior+1e-7*np.eye(6)
    rhs=mv(A,y0)-x@prior
    delta=np.linalg.solve(lhs,rhs[...,None])[...,0]
    return cost,delta

def converge(g,a,robust,iterations=80,tol=.0001,warmup=3):
    n=len(g['end'])
    x=np.zeros((n,6));x[:,:3]=START
    active=g['count']>=6
    count=np.zeros(n,int)
    status=np.full(n,'missing',dtype='<U12')
    status[active]='iteration'
    last=np.full(n,np.nan)
    for k in range(iterations):
        ids=np.flatnonzero(active)
        if not len(ids):break
        p=x[ids]
        t=np.where(g['valid'][ids],g['dt'][ids],0)[...,None]
        args=(t,g['i'][ids],g['j'][ids],a,g['y'][ids],g['valid'][ids],robust and k>=warmup)
        c,d=evalstep(p,*args)
        jump=np.maximum(norm(d[:,:3]),norm(d[:,:3]-STEP*d[:,3:]))
        count[ids]+=1
        last[ids]=jump
        if k>=3:
            done=jump<=tol
            status[ids[done]]='small step'
            active[ids[done]]=False
        trial=p+d/np.maximum(1,jump/2)[:,None]
        for line in range(12):
            bad=evalstep(trial,*args,need_j=False)>c+1.e-10
            if not bad.any():break
            trial[bad]=(p[bad]+trial[bad])*.5
        if bad.any():
            trial[bad]=p[bad]
            status[ids[bad]]='line search'
            active[ids[bad]]=False
        x[ids]=trial
        off=norm(trial[:,:3])>=20
        status[ids[off]]='diverged';active[ids[off]]=False
    t=np.where(g['valid'],g['dt'],0)[...,None]
    c=evalstep(x,t,g['i'],g['j'],a,g['y'],g['valid'],robust,need_j=False)
    _,J=direction(a,g['i'],g['j'],x[:,None,:3]+t*x[:,None,3:])
    lam=np.linalg.eigvalsh(tr(J)@(J*g['valid'][...,None]))[:,0]
    status[(status=='small step')&(lam<=1e-4)]='rank'
    return x,status,count,last,c

def direct(g,k,a,estimate,robust):
    use=g['valid'][k]
    t=g['dt'][k,use]
    y=g['y'][k,use]
    ai=a[g['i'][k,use]];aj=a[g['j'][k,use]]
    def residual(x):
        pos=x[:3]+t[:,None]*x[3:]
        err=(norm(pos-aj)-norm(pos-ai)-y)/SCALE
        obs=np.sign(err)*np.sqrt(np.log1p(err**2)) if robust else err
        return np.r_[obs,x[3:]/VSIG]
    v=residual(estimate)
    ref=least_squares(residual,estimate,jac='3-point',ftol=1e-12,xtol=1e-12,gtol=1e-12,max_nfev=150)
    return dict(remaining_mm=norm(estimate[:3]-ref.x[:3])*1000,initial_cost=norm(v)**2/2,final_cost=ref.cost)

def run():
    out=folder('tdoa')
    a=anchors()
    frames=[];tests=[];cuts=[]
    for p in sorted((out/'series').glob('const4*.npz')):
        d=np.load(p)
        info=split_key(p.stem)
        g=pack(d['t'],d['i'],d['j'],d['obs_m'])
        close=cycle(g) if info['mode']==2 else np.full(len(g['end']),np.nan)
        s,valid=interpolate(d['reference_s'],d['antenna_m'],g['end'])
        for robust in (False,True):
            method='cauchy' if robust else 'linear'
            x,status,its,last,cost=converge(g,a,robust)
            good=status=='small step'
            sample=np.flatnonzero(good)
            for k in sample[np.linspace(0,len(sample)-1,5).astype(int)]:
                tests.append(dict(**info,method=method,slot=k,**direct(g,k,a,x[k],robust)))
            err=1000*norm(s-x[:,:3])
            df=pd.DataFrame(dict(**info,method=method,t=g['end'],count=g['count'],ref=valid,status=status,
                issued=good,iterations=its,last_mm=last*1000,loss=cost,closure_mm=close,
                error_mm=np.where(good&valid,err,np.nan),candidate_mm=np.where(valid&(g['count']>=6),err,np.nan)))
            frames.append(df)
            print(p.stem,method,len(df),sum(good),round(df.error_mm.quantile(.95),2),flush=True)
    tab=pd.concat(frames,ignore_index=True)
    tab.to_csv(out/'refined.csv.gz',index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
    test=pd.DataFrame(tests)
    test.to_csv(out/'refined-direct.csv',index=False)
    print(test.groupby('method').remaining_mm.quantile([.5,.95,1.]).round(5))
    records=[]
    for (trial,mode,method),block in tab.groupby(['trial','mode','method']):
        records.append(dict(trial=trial,mode=mode,method=method,**summarize(block)))
    pd.DataFrame(records).to_csv(out/'refined-groups.csv',index=False)
    ref=get(out/'window-design.json')
    limit=ref['training_limit_mm']
    for name,method in tab.groupby('method'):
        print(name,summarize(method),method.status.value_counts().to_dict())
        portion=method[(method['mode']==2)&(method['key']!='const4-trial1-tdoa2-traj1')]
        if name=='cauchy':
            for label,layout in [('all',portion),*list(portion.groupby('trial'))]:
                for policy,mask in [('issued',layout.issued),('complete',layout.issued&layout.closure_mm.notna()),('gated',layout.issued&(layout.closure_mm<=limit))]:
                    w=layout[mask]
                    cuts.append(dict(trial=label,policy=policy,requests=len(layout),issued=len(w),ref=int(w.ref.sum()),
                        pass20=(w.error_mm<=20).sum(),miss100=(w.error_mm>100).sum(),
                        median_mm=w.error_mm.median(),p95_mm=w.error_mm.quantile(.95),peak_mm=w.error_mm.max()))
    c=pd.DataFrame(cuts)
    c.to_csv(out/'refined-closure.csv',index=False)
    print(c.head(3).round(2).to_string(index=False))
if __name__=='__main__':run()
