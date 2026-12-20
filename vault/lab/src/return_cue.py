"""Move equal time suppression from known loss to measured reacquisition.
The first 70 ms and 90 ms values are development settings. Separate stress trajectories
test transport without selecting new settings. No device-free radio data is paired.
"""
from cue import *
CASES=[('original',6319,1.,150,200,0),('short',41298,1.,167,75,0),
       ('late',52906,1.,133,200,85),('fast',85316,1.6,101,250,86),('slow',202701,.72,62,300,87)]
def after_return(age):
    # Strictly online. No hint, future packet, scenario ID or pose errors enter.
    ever=False;stale=False
    clock=100000;elapsed=[]
    for value in age:
        if value<=80:
            if ever and stale:clock=0
            stale=False;ever=True
        elif ever:stale=True
        elapsed.append(clock)
        clock+=10
    return np.asarray(elapsed)
def records():
    with np.load(RUN/'wifi/cue.npz') as base:
        for case,root,rate,on,duration,jitter in CASES:
            y,z=create('chain',root=root,rate=rate)
            for mode in ('biased','gate','ranges','inertial'):
                cfg=replace(standard('chain',mode,duration),onset=on,jitter_seed=jitter)
                if case=='original':
                    t,age,q=[base[mode+'_'+s] for s in ('t','age','quality')]
                    err={s:base[mode+'_'+s] for s in ('centre','tip','forecast')}
                else:t,age,q,err=measurements(y,z,cfg)
                yield case,mode,cfg,t,age,q,err
def run_test():
    out=folder('wifi')
    rows=[];raw={};draws=[]
    for case,mode,cfg,t,age,q,err in records():
        a,b=10*cfg.onset,10*cfg.end
        blind=loss(t,a,b)
        elapsed=after_return(age)
        raw.update({case+'_'+mode+'_'+key:v for key,v in dict(age=age,q=q,elapsed=elapsed,**err).items()})
        stable=select(age,q,blind)['fresh80']
        bad=np.stack([err[k]>l for k,l in [('centre',20),('tip',20),('forecast',50)]])
        union=bad.any(axis=0)
        baseline=stable&(t>=60)[:,None]
        # The oracle and the matched hold use exactly the same number of slots per draw.
        # This last comparison is retrospective. The constant 70 and 90 ms rules are causal.
        count=baseline[blind].sum(0)
        post=baseline&(t>=b)[:,None]
        skip=post&(np.cumsum(post,axis=0)<=count[None])
        assert not ((elapsed[post.any(axis=1)]>=100000)).any()
        assert np.array_equal(skip.sum(0),count)
        design={'fresh80':baseline,'exact':baseline&~blind[:,None],'equal':baseline&~skip}
        for k in (20,70,90,150):design['hold'+str(k)]=baseline&(elapsed>=k)[:,None]
        assert (design['exact'].sum(0)==design['equal'].sum(0)).all()
        for method,mask in design.items():
            wrong=mask&union
            lag=[]
            for i in range(mask.shape[1]):
                ids=np.flatnonzero(mask[:,i]&(t>=b))
                first=t[ids[0]]-b if ids.size else np.nan
                lag.append(first)
                draws.append(dict(case=case,mode=mode,method=method,draw=i,sent=mask[:,i].sum(),
                    wrong=wrong[:,i].sum(),first_ms=first,first_wrong=bool(wrong[ids[0],i]) if ids.size else None))
            rows.append(dict(case=case,mode=mode,method=method,requested=int(sum(t>=60)*q.shape[1]),
                   sent=int(mask.sum()),valid_bad=wrong.sum(),valid_good=(mask&~union).sum(),
                   bad_trials=wrong.any(axis=0).sum(),bad_before=(wrong&(t<a)[:,None]).sum(),
                   bad_during=wrong[blind].sum(),bad_after=wrong[t>=b].sum(),lag_max_ms=np.nanmax(lag),
                   lag_min_ms=np.nanmin(lag),first_count=sum(np.isfinite(lag)),skipped=int(baseline.sum()-mask.sum()),
                   centre_wrong=int((mask&bad[0]).sum()),tip_wrong=int((mask&bad[1]).sum()),forecast_wrong=int((mask&bad[2]).sum())))
        print(case,mode,count.min(),count.max(),flush=True)
    x=pd.DataFrame(rows)
    np.savez_compressed(out/'return-cue.npz',**raw)
    x.to_csv(out/'return-cue.csv',index=False)
    pd.DataFrame(draws).to_csv(out/'return-draws.csv',index=False)
    dump(out/'return-config.json',dict(keys=['case','root','motion_rate','gap_start_ticks','gap_duration_ticks','jitter_seed'],
        cases=CASES,units='10 ms ticks, jitter 0 to 4 additional ticks when seeded, one route per condition',
        fixed_ms=[20,70,90,150],design='The first condition sets development values. Matched hold on others uses a retrospective count. Fixed holds start at first fresh optical receipt after age >80 ms.'))
    print(x.query("mode=='biased' & method!='hold150'")[['case','method','sent','valid_bad','valid_good','lag_max_ms','bad_during','bad_after']].to_string(index=False))
if __name__=='__main__':run_test()
