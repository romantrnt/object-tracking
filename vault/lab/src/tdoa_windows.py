"""Asynchronous radio-only short-window estimates from UTIL constellation 4.
One solve per non-overlapping window. Raw signed differences and a surveyed array are the only external inputs.
"""
from tdoa import *
from scipy.optimize import least_squares

STEP=.100
SCALE=.20
VSIG=1.2
MAXIT=12
START=np.array([0.,0.,1.5])
def pack(times,i,j,y,step=STEP):
    n=int(np.floor(times[-1]/step))
    slot=np.floor(times/step).astype(int)
    use=slot<n
    slot=slot[use]
    count=np.bincount(slot,minlength=n)
    end=(np.arange(n)+1)*step
    w=count.max()
    idx=np.cumsum(count)-count
    b=np.arange(len(slot))-idx[slot]
    def grid(data):
        x=np.zeros((n,w),dtype=data.dtype)
        x[slot,b]=data[use]
        return x
    return dict(i=grid(i),j=grid(j),y=grid(y),dt=grid(times)-end[:,None],valid=np.arange(w)<count[:,None],
        end=end,count=count)
def direction(a,i,j,s):
    u=s-a[i];v=s-a[j]
    du=norm(u);dv=norm(v)
    return dv-du,v/dv.clip(1e-6)[...,None]-u/du.clip(1e-6)[...,None]
def solve(g,a,method,keep=False):
    n=len(g['end'])
    cv=method!='constant'
    width=6 if cv else 3
    x=np.zeros((n,width))
    x[:,:3]=START
    t=np.where(g['valid'],g['dt'],0)[...,None]
    W=np.eye(width)[None]
    prior=np.diag([0.]*3+([SCALE**2/VSIG**2]*3 if cv else []))
    for it in range(MAXIT):
        s=x[:,None,:3]+t*x[:,None,3:] if cv else x[:,None,:3]
        est,J=direction(a,g['i'],g['j'],s)
        err=g['y']-est
        H=np.concatenate([J,J*t],axis=2) if cv else J
        weight=g['valid'].astype(float)
        if method=='cauchy' and it>=3:
            weight/=1+(err/SCALE)**2
        loss=tr(H)*weight[:,None]
        A=loss@H
        rhs=mv(loss,err)-x@prior
        d=np.linalg.solve(A+prior+1.e-6*W,rhs[...,None])[...,0]
        factor=np.maximum(1,norm(d[:,:3])/2)
        x+=d/factor[:,None]
    # No truth in the validity check. Retain and count all unsupported windows.
    s=x[:,None,:3]+t*x[:,None,3:] if cv else x[:,None,:3]
    est,J=direction(a,g['i'],g['j'],s)
    rms=np.sqrt(((g['y']-est)**2*g['valid']).sum(1)/np.maximum(1,g['count']))
    lam=np.linalg.eigvalsh(tr(J)@(J*g['valid'][...,None]))[:,0]
    ok=(g['count']>=6)&(lam>1.e-4)&(norm(x[:,:3])<20)&np.isfinite(x).all(1)
    return x,ok,rms,lam,norm(d[:,:3])
def verify(out,packets,a):
    # Independent trust-region implementation and numerical Jacobian. No outer loss on v prior.
    x,ok,*_=solve(packets,a,'linear')
    rows=[]
    for k in np.linspace(0,len(x)-1,16).astype(int):
        tp=packets['valid'][k]
        dt=packets['dt'][k,tp]
        ai=a[packets['i'][k,tp]]
        aj=a[packets['j'][k,tp]]
        y=packets['y'][k,tp]
        def cost(pv):
            s=pv[:3]+dt[:,None]*pv[3:]
            err=norm(s-aj)-norm(s-ai)-y
            return np.r_[err/SCALE,pv[3:]/VSIG]
        fit=least_squares(cost,np.r_[START,0.,0.,0.],jac='3-point',xtol=1e-12,ftol=1e-12,gtol=1e-12)
        rows.append(dict(window=k,valid=ok[k],deviation_mm=1000*norm(x[k,:3]-fit.x[:3]),
                cost_direct=fit.cost,cost_iteration=norm(cost(x[k]))**2/2))
    frame=pd.DataFrame(rows)
    frame.to_csv(out/'direct.csv',index=False)
    print('Direct check',frame.deviation_mm.max(),flush=True)
def cycle(g):
    # Closure uses one median per directed edge in 0->1->...->7->0. It is a consistency diagnostic.
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        y=np.column_stack([np.nanmedian(np.where(g['valid']&(g['i']==i)&(g['j']==(i+1)%8),g['y'],np.nan),axis=1) for i in range(8)])
    return abs(y.sum(axis=1))*1000

def summarize(g):
    valid=g.issued.astype(bool); truth=g.ref.astype(bool)
    e=g.error_mm[truth&valid]
    return dict(requested=len(g),issued=int(valid.sum()),ref=int(truth.sum()),scored=len(e),missing_ref=int((valid&~truth).sum()),
        median_mm=e.median(),p95_mm=e.quantile(.95),peak_mm=e.max(),
        ok20=int((e<=20).sum()),ok100=int((e<=100).sum()),over100=int((e>100).sum()),
        fraction20_all=(e<=20).sum()/len(g),fraction100_all=(e<=100).sum()/len(g),
        max_last_step_mm=g.last_mm[valid].max(),last_gt_1mm=int((g.last_mm[valid]>1).sum()))
def run():
    dest=folder('tdoa')
    a=anchors()
    results=[];rows=[];sample=[]
    for p in sorted((dest/'series').glob('const4*.npz')):
        label=p.stem
        st=split_key(label)
        d=np.load(p)
        g=pack(d['t'],d['i'],d['j'],d['obs_m'])
        close=cycle(g) if st['mode']==2 else np.full(len(g['end']),np.nan)
        truth,ref=interpolate(d['reference_s'],d['antenna_m'],g['end'])
        if not rows:
            assert label=='const4-trial1-tdoa2-traj1'
            verify(dest,g,a)
        for meth in ['constant','linear','cauchy']:
            x,ok,rms,lam,last=solve(g,a,meth)
            e=1000*norm(x[:,:3]-truth)
            df=pd.DataFrame(dict(**st,method=meth,t=g['end'],count=g['count'],issued=ok,ref=ref,
                error_mm=np.where(ok&ref,e,np.nan),rms_mm=rms*1000,smallest=lam,last_mm=last*1000,closure_mm=close))
            rows.append(df)
            results.append(dict(**st,method=meth,**summarize(df)))
            if st['track']==1 and st['mode']==2 and st['trial'] in [1,3,5,6]:
                trajectory=df.copy()
                for i,k in enumerate('xyz'):
                    trajectory[k]=x[:,i]
                    trajectory['ref_'+k]=np.where(ref,truth[:,i],np.nan)
                sample.append(trajectory)
        print(label,len(g['end']),round(results[-1]['p95_mm'],3),results[-1]['issued'],flush=True)
    table=pd.concat(rows,ignore_index=True)
    table.to_csv(dest/'windows.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
    pd.concat(sample).to_csv(dest/'sample.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    per=pd.DataFrame(results)
    per.to_csv(dest/'per-flight.csv',index=False)
    blocks=[]
    for (trial,mode,meth),u in table.groupby(['trial','mode','method']):
        blocks.append(dict(trial=trial,mode=mode,method=meth,**summarize(u)))
    reported=pd.DataFrame(blocks)
    reported.to_csv(dest/'window-groups.csv',index=False)
    print(reported.query('method=="cauchy"').round(3).to_string(index=False))
    train=(table['key']=='const4-trial1-tdoa2-traj1')&(table['method']=='cauchy')
    threshold=table[train].closure_mm.quantile(.90)
    evals=table[(table['method']=='cauchy')&~train&(table['mode']==2)].copy()
    evals['complete']=evals.closure_mm.notna()
    evals['emit']=evals.issued&(evals.closure_mm<=threshold)
    checkpoint=[]
    for k,u in [('all',evals),*list(evals.groupby('trial'))]:
        sel=u[u.emit]
        checkpoint.append(dict(trial=k,limit_mm=threshold,requested=len(u),complete=int(u.complete.sum()),emitted=int(u.emit.sum()),
            ref=int(u.ref.sum()),verified=int(sel.ref.sum()),ok20=int((sel.error_mm<=20).sum()),ok100=int((sel.error_mm<=100).sum()),
            over100=int((sel.error_mm>100).sum()),fraction_all20=(sel.error_mm<=20).sum()/len(u),
            p95_mm=sel.error_mm.quantile(.95),max_mm=sel.error_mm.max(),without_gate_p95_mm=u.error_mm.quantile(.95)))
    gate=pd.DataFrame(checkpoint);gate.to_csv(dest/'closure.csv',index=False)
    print(gate.round(3).to_string(index=False))
    dump(dest/'window-design.json',dict(seconds=STEP,start=START,minimum_packets=6,iterations=MAXIT,
        cauchy_m=SCALE,velocity_prior_mps=VSIG,output_guard='minimum eigenvalue Hpos^T Hpos >1e-4, finite, distance to origin <20 m',
        closure_calibration='90th percentile of complete cycle magnitudes in const4-trial1-tdoa2-traj1 only',
        training_limit_mm=threshold,endpoint='End of each full, non-overlapping 100 ms window. No use of future observations. Fit time not included.',
        method='Every window starts at the same array centre approximation. constant: static. linear: constant velocity. cauchy: constant velocity with loss on individual residuals after three plain iterations.',
        reference='Position of tag at the end of the window, interpolated from onboard recorded Vicon if within reference and gap at most 20 ms.'))
if __name__=='__main__':run()
