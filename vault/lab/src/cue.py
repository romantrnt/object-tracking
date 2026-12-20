"""An ideal optical loss indicator. This test has no synchronized Wi-Fi observations.
Use the existing packet replay including capture age, uncertainty, propagation and return.
"""
from navigation import *
from dataclasses import replace
def ages(messages,N):
    delivered=np.full(N+1,-10000,dtype=int)
    for now,at,capture,kind in messages:
        if kind in 'il':
            assert at<=now and capture<=now
            delivered[now]=max(delivered[now],capture)
    return (np.arange(1,N+1)-np.maximum.accumulate(delivered)[1:])*10
def loss(t,lo,hi,delay=0):
    return ((t>=lo+delay)&(t<hi+delay))
def pure(m):
    m=np.asarray(m,bool)
    a=np.diff(np.r_[False,m,False].astype(int))
    return max([0,*list(np.flatnonzero(a<0)-np.flatnonzero(a>0))])
def measurements(y,z,cfg):
    history,_,_,_,_,messages=replay(z,cfg)
    p=np.stack([s.p for s in history])
    v=np.stack([s.v for s in history])
    r=np.stack([s.r for s in history])
    b=np.stack([s.bg for s in history])
    t=np.arange(1,len(history)+1)
    e=p-y.p[t,None,:]
    et=e+(r-y.r[t,None])@TIP
    r30=r@sf.rot_jac((z.imu[...,3:]-b)*.03)[0]
    pred=hit(p+v*.03+r30@TIP,r30[...,1])
    wall=hit(y.p+y.r@TIP,y.r[...,1])
    d=dict(centre=1000*norm(e),tip=1000*norm(et),forecast=1000*norm(pred-wall[t+3,None]))
    assert all(np.isfinite(e).all() for e in d.values())
    return t*10,ages(messages,len(t)),1000*np.stack([s.tip_sd() for s in history]),d
def select(age,quality,blocked):
    trusted=quality<=20
    age=np.broadcast_to(age[:,None],trusted.shape)
    received=age<100000
    standard=(age<=80)&trusted
    return dict(all=np.ones_like(trusted),confidence=received&trusted,
                confidence_hint=received&trusted&~blocked[:,None],
                fresh80=standard,fresh80_hint=standard&~blocked[:,None],
                fresh40=(age<=40)&trusted,fresh20=(age<=20)&trusted)
def run():
    out=folder('wifi')
    y,z=create('chain')
    saved={};totals=[];comp=[];returns=[];shift=[]
    # Full shared gap. No consumer faults or trigger gaps. Second family tests partial optical continuation.
    for mode in ['inertial','ranges','biased','gate','ir','lighthouse','visible']:
        cfg=standard('chain',mode)
        t,age,q,err=measurements(y,z,cfg)
        with np.load(RUN/'chain'/(mode+'.npz')) as old:
            for s,k in [('tip','tip_mm'),('forecast','predict30_mm')]:
                np.testing.assert_allclose(err[s],old[k],atol=1.e-8,rtol=1.e-10)
        blocked=loss(t,10*cfg.onset,10*cfg.end)&(not bool(cfg.optical))
        saved.update({mode+'_'+s:v for s,v in dict(t=t,age=age,quality=q,blocked=blocked,**err).items()})
        decisions=select(age,q,blocked)
        fail={s:e>mm for s,e,mm in [('centre',err['centre'],20),('tip',err['tip'],20),('forecast',err['forecast'],50)]}
        fail['any']=np.logical_or.reduce(list(fail.values()))
        for region,active in [('session',t>=10),('warm',t>=60),('gap',loss(t,1500,3500)),('return',loss(t,3500,3610))]:
            for name,mask in decisions.items():
                use=mask[active]
                g=dict(mode=mode,region=region,rule=name,requested=use.size,published=use.sum(),withheld=use.size-use.sum(),
                       coverage=use.mean(),max_hold_ms=10*max(pure(~a) for a in use.T))
                for key,bad in fail.items():
                    g[key+'_wrong']=int((use&bad[active]).sum())
                    g[key+'_good']=int((use&~bad[active]).sum())
                    g[key+'_complete']=int((use&~bad[active]).all(axis=0).sum())
                totals.append(g)
        for j in range(len(z.p0)):
            for name,mask in decisions.items():
                active=np.flatnonzero((t>=3500)&mask[:,j])
                first=int(active[0]) if len(active) else None
                safe=next((i for i in active if i+10<len(t) and mask[i:i+11,j].all() and not fail['any'][i:i+11,j].any()),None)
                returns.append(dict(mode=mode,draw=j,rule=name,delay_ms=t[first]-3500 if first is not None else np.nan,
                            first_wrong=fail['any'][first,j] if first is not None else np.nan,
                            first_complete_100_ms=t[safe]-3500 if safe is not None else np.nan))
        if cfg.optical:continue
        for method in ['fresh80','confidence']:
            valid=decisions[method];marked=valid&blocked[:,None]
            # Given identical quotas per draw, expected number removed by uniform random suppression.
            # Also compare a causal control with an exact mask delayed in 10 ms increments.
            for key,bad in fail.items():
                m=t>=60
                a,b,c=valid[m],marked[m],bad[m]
                count=b.sum(axis=0);f=(c&a).sum(axis=0);q0=a.sum(axis=0)
                uniform=count*f/q0
                comp.append(dict(mode=mode,rule=method,budget=key,candidates=a.sum(),errors=f.sum(),removed=count.sum(),
                    caught=(b&c).sum(),lost_good=(b&~c).sum(),random_caught=uniform.sum(),
                    perfect_error_caught=np.minimum(count,f).sum()))
            for delay in [0,10,20,30,40,50,60,70,80,100,125,250,500,1000,2000]:
                m=(t>=60)&loss(t,1500,3500,delay)
                removed=valid&m[:,None]
                g=dict(mode=mode,rule=method,delay_ms=delay,skipped=removed.sum())
                for key,bad in fail.items():g['caught_'+key]=(removed&bad).sum()
                shift.append(g)
        print(mode,decisions['fresh80'].sum(),(decisions['fresh80']&fail['any']).sum(),flush=True)
    np.savez_compressed(out/'cue.npz',**saved)
    for f,rows in [('cue-totals',totals),('cue-benefit',comp),('cue-return',returns),('cue-delay',shift)]:
        pd.DataFrame(rows).to_csv(out/(f+'.csv'),index=False,float_format='%.12g')
    md=pd.DataFrame(comp)
    print(md[md.budget.isin(['tip','any'])].to_string(index=False))
    dump(out/'cue-config.json',dict(seed=6319,draws=32,tick_ms=10,blocked_ms=[1500,3500],quality_max_mm=20,
        budgets_mm=dict(centre=20,tip=20,forecast=50),forecast_ms=30,warm_from_ms=60,
        observation='Synthetic exact simultaneous optical loss only. No Wi-Fi or motion labels joined.',
        return_check='First complete 11-point window with all three errors within limits. Retrospective scoring only.'))
if __name__=='__main__':run()
