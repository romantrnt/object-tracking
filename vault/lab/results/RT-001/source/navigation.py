"""Clock handling, updates and reports for the independent square-root ESKF."""
from dataclasses import dataclass,asdict
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from scipy.stats import chi2
from common import RUN,REPO,NODES,norm,tr,hit,mv,TIP,TAG,folder,dump,get
import sqrt_filter as sf
from synthetic import create

@dataclass(frozen=True)
class Plan:
    family:str
    mode:str
    duration:int=200
    onset:int=150
    ir_factor:tuple=()         # optional lower 6 by 6 factor in metres and radians
    ir_sd:tuple=()             # optional per-axis position uncertainty for the transfer study
    ir_deg:tuple=()            # optional per-axis local rotation uncertainty
    optical:str=''             # streams retained during loss
    radio:bool=False
    bias:float=0.
    hard:bool=False
    cauchy:bool=False
    assumed_sd:float=.06
    at_receipt:str=''          # channels intentionally applied at arrival
    anchors:tuple=tuple(range(9))
    extra_delay:int=0           # radio only, 10 ms ticks
    jitter_seed:int=0
    reject_mod:int=0
    common_pose:float=0.       # repeated world x translation added to both optical poses
    @property
    def end(self):return self.onset+self.duration
    @property
    def chain(self):return self.family=='chain'

def standard(family,name,duration=200):
    if family=='sync':
        return Plan(family,name,duration,radio=name!='imu',bias=.45 if name in ['biased','gated','robust'] else 0.,
                    hard=name=='gated',cauchy=name=='robust',assumed_sd=.02 if name=='mismatch' else .06)
    return Plan(family,name,duration,optical={'visible':'il','ir':'i','lighthouse':'l'}.get(name,''),
                radio=name in ('ranges','arrival','biased','gate'),bias=.45 if name in ('gate','biased') else 0.,
                hard=name=='gate',at_receipt='ilu' if name=='arrival' else '')

def packets(sensors,cfg):
    """Assemble observable packets with physical capture, host delivery and filter update tick."""
    streams=[('i',2,int(cfg.chain),sensors.ir,cfg.ir_factor or cfg.ir_sd or .004,cfg.ir_deg or .18)]
    if cfg.chain:streams.append(('l',4,2,sensors.lh,.007,.30))
    if cfg.radio:streams.append(('u',10,5*int(cfg.chain)+cfg.extra_delay,sensors.range_m,0.,0.))
    jitter=np.random.default_rng(cfg.jitter_seed)
    end=len(sensors.imu)
    events=[]
    for name,period,base,raw,sd,deg in streams:
        for s in range(period,end+1,period):
            blind=cfg.onset<=s<cfg.end
            if name=='u':
                if not blind or (cfg.reject_mod and ((s-cfg.onset)//period+1)%cfg.reject_mod==0):continue
                obs=raw[s].copy()
                obs[:,[0,4]]+=cfg.bias
            else:
                if blind and name not in cfg.optical:continue
                d=raw[s,:,:3]+np.array([cfg.common_pose,0,0])
                obs=(d,Rotation.from_quat(raw[s,:,3:]).as_matrix(),sd,deg)
            lag=base+(int(jitter.integers(0,5)) if cfg.jitter_seed else 0)
            arrives=s+lag
            if arrives>end:continue
            at=arrives if name in cfg.at_receipt else s
            events.append((arrives,at,s,name,obs))
    return sorted(events,key=lambda row:row[:4])

def replay(z,cfg,*,full_checkpoints=(),incoming=None):
    """Chronology of received information, with immutable published states.

    Each emission recomputes from the last unaffected state. Revisited updates are
    applied in stable stream order. Statistics count only newly received packets.
    The entire state history is retained in this offline reference implementation.
    """
    N=len(z.p0)
    messages=packets(z,cfg) if incoming is None else incoming
    arrivals=defaultdict(list)
    for deliver,at,s,name,obs in messages:arrivals[deliver].append((at,s,name,obs))
    known=defaultdict(list)
    x0=sf.initialize(z.p0,z.v0,z.r0)
    cache={0:x0}
    emissions=[]; drops=[]; mask=[]; diagnostics=[]; replay_len=[]
    def tick(x,index,deadline,*,log=False):
        inertial=z.imu[index-1]
        x=sf.predict(x,inertial[:,:3],inertial[:,3:])
        for source,captured,received,obs in sorted(known[index],key=lambda q:q[:3]):
            if source=='w':
                kind,p,r,L=obs
                err=np.column_stack([p-x.p,sf.log3(tr(x.r)@r)])
                rows={'rotation':slice(3,6),'position':slice(0,3),'full':slice(0,6)}[kind]
                x=sf.update(x,sf.HPOSE[rows],err[:,rows],L)[0]
                continue
            if source!='u':
                x=sf.optical(x,*obs)
                continue
            for a in cfg.anchors:
                x,nis,reject=sf.ranging(x,obs[:,a],NODES[a],sd=cfg.assumed_sd,gate=cfg.hard,cauchy=cfg.cauchy)
                if log and received==deadline:
                    diagnostics.append((captured,received,a,nis,reject))
                    drops[-1]+=reject
        return x
    for now in range(1,len(z.imu)+1):
        first=now
        code=0
        for at,s,key,obs in arrivals[now]:
            known[at].append((key,s,now,obs))
            code|={'i':1,'l':2,'u':4,'w':8}[key]
            first=min(first,at)
        mask.append(code)
        drops.append(np.zeros(N,dtype=int))
        x=cache[first-1]
        for t in range(first,now+1):
            x=tick(x,t,now,log=True)
            cache[t]=x
        if now in full_checkpoints:
            check=x0
            for t in range(1,now+1):check=tick(check,t,now)
            for u,v in zip(x,check):np.testing.assert_allclose(u,v,rtol=0,atol=5e-12)
        emissions.append(x)
        replay_len.append(now-first)
    return emissions,np.asarray(mask),np.stack(drops),diagnostics,np.array(replay_len),[row[:4] for row in messages]

def score(truth,z,cfg,checks=()):
    """Evaluation only. Ground truth has no entry to the replay function."""
    history,mask,drops,diag,steps,events=replay(z,cfg,full_checkpoints=checks)
    T=len(history); N=len(z.p0)
    p,v,r,ba,bg=[np.stack([s[i] for s in history]) for i in range(5)]
    ids=np.arange(1,T+1)
    tp=truth.p+truth.r@TIP
    estimated=p+r@TIP
    d=r[...,1]
    angle=np.rad2deg(norm(sf.log3(tr(r)@truth.r[ids,None])))
    error=1000*norm(estimated-tp[ids,None])
    rms=1000*np.stack([s.tip_sd() for s in history])
    blind=slice(cfg.onset-1,cfg.end-1)
    e=cfg.end-1
    nees=sf.nees(history[e-1],truth.p[e],truth.v[e],truth.r[e],truth.ba[e],truth.bg[e])
    NIS=np.array([row[3] for row in diag]) if diag else np.empty((0,N))
    rejection=np.array([row[4] for row in diag]) if diag else np.empty((0,N),bool)
    labels=np.array([a in (0,4) and cfg.bias!=0 for _,_,a,_,_ in diag],dtype=bool)
    values=dict(tip_mm=error,angle_deg=angle)
    slots={'time_ms':10*ids,'fresh':mask,'rejected':drops,'replayed':steps,
        'p_m':p,'v_mps':v,'r':r,'ba':ba,'bg':bg,'tip_m':estimated,'tip_rms_mm':rms}
    if cfg.chain:
        axis=truth.r[...,1]
        walls=hit(tp,axis)
        pos=hit(estimated,d)
        ahead=r@sf.rot_jac((z.imu[...,3:]-bg)*.03)[0]
        horizon=hit(p+.03*v+ahead@TIP,ahead[...,1])
        values=dict(tip_mm=error,wall_mm=1000*norm(pos-walls[ids,None]),hold30_mm=1000*norm(pos-walls[ids+3,None]),
                    predict30_mm=1000*norm(horizon-walls[ids+3,None]),angle_deg=angle)
        slots.update(wall_m=pos,forecast_m=horizon)
    for name,x in values.items():
        if not np.isfinite(x).all():raise ValueError(f'Nonfinite {name} in {cfg.mode}. Report invalid intersections separately.')
    peaks=np.column_stack([arr[blind].max(axis=0) for arr in values.values()])
    subset=pd.DataFrame(peaks,columns=list(values))
    subset['nees']=nees
    subset['pass_tip']=peaks[:,0]<=20
    subset['pass_tip']=subset['pass_tip'].astype(int)
    subset['draw']=np.arange(N)
    if len(NIS):subset['nis']=NIS.mean(axis=0)
    summary=dict(family=cfg.family,mode=cfg.mode,duration_ms=cfg.duration*10,n=N,median_peak_mm=np.median(peaks[:,0]),
        p95_peak_mm=np.quantile(peaks[:,0],.95,method='inverted_cdf'),worst_mm=peaks[:,0].max(),
        pass_count=int((peaks[:,0]<=20).sum()),median_angle_deg=np.median(peaks[:,-1]),mean_nees=nees.mean(),
        mean_nis=NIS.mean() if len(NIS) else None,rejected_pct=100*rejection.mean() if len(NIS) else None,
        biased_rejected_pct=100*rejection[labels].mean() if labels.any() else None,
        clear_rejected_pct=100*rejection[~labels].mean() if (~labels).any() else None)
    if cfg.chain:
        summary.update(peak_wall_mm=np.median(peaks[:,1]),hold_mm=np.median(peaks[:,2]),predict_mm=np.median(peaks[:,3]),
                       forecast_wins=int((peaks[:,3]<peaks[:,2]).sum()))
    # The first-draw state and every trial's error trace make summaries auditable.
    sample={key:(value if value.ndim==1 else value[:,0]) for key,value in slots.items()}
    sample.update({key:arr[:,0] for key,arr in values.items()})
    packet_log=np.array([[a,b,c,1+'ilu'.index(k) if k!='u' else 4] for a,b,c,k in events],dtype=int)
    innovation=np.array([[k*10,now*10,a+1,nis[0],int(rejected[0])] for k,now,a,nis,rejected in diag])
    return dict(summary=summary,by_seed=subset,trace=sample,packet=packet_log,diagnostic=innovation,errors=values,
                nees=nees,full_nis=NIS,full_rejections=rejection)

def bootstrap(x,y,root=42):
    dif=x-y
    samples=np.random.default_rng(root).choice(dif,(20000,len(dif)),replace=True)
    lo,hi=np.percentile(np.median(samples,axis=1),[2.5,97.5])
    return dict(median_delta_mm=np.median(dif),ci_low_mm=lo,ci_high_mm=hi,wins=int((dif<0).sum()))

def report(family):
    chain=family=='chain'
    mdir=folder(family)
    ref=get(REPO/('docs/chain.json' if chain else 'docs/inertial.json'))
    controls=['visible','ir','lighthouse','inertial','ranges','arrival','biased','gate'] if chain else ['imu','clean','biased','gated','mismatch','robust']
    truth,z=create(family,export=True)
    summaries=[]; trials=[]; plans=[]; matches=[]; paired=[]
    for duration in ([200] if chain else [25,200]):
        runs={}
        for mode in controls:
            cfg=standard(family,mode,duration)
            plans.append(asdict(cfg))
            res=score(truth,z,cfg,checks=(155,351,420) if mode=='ranges' else ())
            stats=res['summary']
            prefix=mode if chain else f'{duration*10}-{mode}'
            print(prefix,stats['median_peak_mm'],stats['pass_count'],stats['mean_nees'],flush=True)
            summaries.append(stats)
            trial=res['by_seed']
            runs[mode]=trial.tip_mm.to_numpy()
            trials.append(trial.assign(mode=mode,duration_ms=duration*10))
            sample=res['trace']
            flat={}
            for k,v in sample.items():
                if k=='r':
                    q=Rotation.from_matrix(v).as_quat()
                    for j,c in enumerate('xyzw'):flat['q'+c]=q[:,j]
                elif v.ndim==1:flat[k]=v
                else:
                    for j,c in enumerate('xyz'[:v.shape[1]] if v.shape[1]==3 else 'uv'):flat[k+'_'+c]=v[:,j]
            pd.DataFrame(flat).to_csv(mdir/(prefix+'.csv'),index=False)
            pd.DataFrame(res['packet'],columns=['delivery_tick','applied_tick','capture_tick','bit']).to_csv(mdir/(prefix+'-packets.csv'),index=False)
            if res['diagnostic'].size:
                pd.DataFrame(res['diagnostic'],columns=['capture_ms','receipt_ms','node','nis','rejected']).to_csv(mdir/(prefix+'-innovations.csv'),index=False)
            np.savez_compressed(mdir/(prefix+'.npz'),**res['errors'],nees=res['nees'],nis=res['full_nis'],rejected=res['full_rejections'])
            if chain:
                target=ref['summary'][mode]
                peaks=trial[list(res['errors'])].to_numpy()
                delta=np.max(np.abs(peaks-target['trials']))
                assert stats['pass_count']==target['passes'] and stats['forecast_wins']==target['forecastWins']
                np.testing.assert_allclose(peaks,target['trials'],rtol=0,atol=1e-7)
                first=np.column_stack([sample['time_ms'],sample['fresh'],sample['rejected'],
                    *[sample[k] for k in res['errors']],sample['tip_m'],sample['wall_m'],sample['forecast_m'],sample['r'][...,1]])
                first_diff=np.max(np.abs(first-ref['series'][controls.index(mode)]))
                assert first_diff<5.2e-8, first_diff
                matches.append([prefix,target['median'][0],stats['median_peak_mm'],delta,first_diff,32*5,420*18])
            else:
                target=next(c for c in ref['cases'] if c['mode']==mode and c['duration_ms']==duration*10)
                delta=np.max(np.abs(runs[mode]-target['peak_mm_by_seed']))
                assert delta<5.01e-5
                for key,val in target.items():
                    if key in ['trace','peak_mm_by_seed','mode'] or val is None:continue
                    np.testing.assert_allclose(stats[key],val,rtol=0,atol=1e-7,err_msg=key)
                trc=np.array(target['trace'])
                idx=(trc[:,0]/10+150-1).astype(int)
                trvalues=np.column_stack([sample['tip_mm'][idx],sample['angle_deg'][idx],sample['tip_rms_mm'][idx]])
                first_diff=np.abs(trvalues-trc[:,1:])
                assert np.all(first_diff<np.array([5.01e-4,5.01e-6,5.01e-4]))
                matches.append([prefix,target['median_peak_mm'],stats['median_peak_mm'],delta,np.max(first_diff),32,trvalues.size])
        pairs=[('ranges','inertial'),('arrival','ranges'),('biased','ranges'),('gate','biased'),('gate','inertial')] if chain else [
            ('clean','imu'),('biased','imu'),('gated','biased'),('gated','imu'),('mismatch','clean'),('robust','gated'),('robust','biased')]
        for treatment,control in pairs:
            stats=bootstrap(runs[treatment],runs[control])
            if not chain:
                target=next(a for a in ref['paired'] if a['mode']==treatment and a['reference']==control and a['duration_ms']==duration*10)
                np.testing.assert_allclose([stats[k] for k in ['median_delta_mm','ci_low_mm','ci_high_mm','wins']],
                    [target['median_delta_mm'],*target['ci95_mm'],target['improved']],rtol=0,atol=1e-7)
            paired.append(dict(duration_ms=duration*10,treatment=treatment,control=control,**stats))
    dump(mdir/'plans.json',plans)
    pd.DataFrame(summaries).to_csv(mdir/'summary.csv',index=False)
    pd.concat(trials).to_csv(mdir/'draws.csv',index=False)
    pd.DataFrame(paired).to_csv(mdir/'paired.csv',index=False)
    pd.DataFrame(matches,columns='experiment upstream_mm independent_mm draw_abs_max trace_abs_max draw_values trace_values'.split()).to_csv(mdir/'against_source.csv',index=False)
    print('Matched source',family,'mean NEES reference interval',chi2.ppf([.025,.975],32*15)/32,flush=True)

if __name__=='__main__':
    import sys
    for family in sys.argv[1:] or ['sync','chain']:report(family)
