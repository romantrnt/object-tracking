"""Synthetic packet replay. All times are model time in ms. No processing latency is injected here."""
from pathlib import Path
import json,sys,itertools,copy
from collections import defaultdict
import numpy as np
import pandas as pd
from fixtures import study,grouped,initial,WINDOWS,MODES,START,END,T,SCHEDULE
from receiver import render,Packet,Receiver
from common import ROOT,hit,norm,tr,TIP,sha,dump
from synthetic import create
from sqrt_filter import log3,nees
CONDITIONS={'same':(6319,1.),'new':(519330,1.),'slow':(202701,.72)}
BOOTS=np.random.default_rng(7802).integers(0,32,size=(5000,32))

def quant(v,prob=.95):return float(np.quantile(v,prob,method='inverted_cdf'))
def paired(now,prior):
    assert len(now)==len(prior)==32
    delta=now-prior
    low,hi=np.percentile(np.median(delta[BOOTS],axis=1),[2.5,97.5])
    return dict(delta=float(np.median(delta)),lo=float(low),hi=float(hi),better=int((delta<0).sum()),unchanged=int((delta==0).sum()))

def errors(x,u,y,t):
    # Uses truth after exposing the pose. A dropped wall hit has a separate status.
    tip,q,uv=render(x,u)
    gt=y.p[t]+y.r[t]@TIP
    wall=hit(y.p[t+3]+y.r[t+3]@TIP,y.r[t+3,:,1])
    assert np.isfinite(wall).all(),('truth outside',t)
    return dict(tip=1000*norm(tip-gt),centre=1000*norm(x.p-y.p[t]),
            attitude=np.rad2deg(norm(log3(tr(x.r)@y.r[t]))),wall=1000*norm(uv-wall),
            q=q*1000,v=1000*norm(x.v-y.v[t]),accel=1000*norm(x.ba-y.ba[t]),gyro=np.rad2deg(norm(x.bg-y.bg[t])))

def one(scene,mode,w,y,z,schedule=SCHEDULE):
    cfg,msgs=study(z,scene,mode,schedule)
    by_tick=grouped(msgs)
    r=initial(z,w,cfg)
    rows=[];packets=[];saved=[];marginal=None
    for k,u in enumerate(z.imu,1):
        x,admitted,n,m,link_gates=r.tick(k,u,by_tick[k])
        age=10*(k-r.last_optical) if r.last_optical is not None else np.nan
        radioage=10*(k-r.last_radio) if r.last_radio is not None else np.nan
        rows.append(dict(time=10*k,age=age,radioage=radioage,replay=n,evaluations=m,states=len(r.states)))
        for s,c,status in admitted:
            touched=link_gates[s] if c=='u' and status=='admitted' else None
            packets.append(dict(channel=c,capture=10*s,receipt=10*k,age=10*(k-s),status=status,
                accepted_links=int(9*len(touched)-touched.sum()) if touched is not None else None))
        saved.append(errors(x,u,y,k))
        if k==END-1:marginal=nees(x,y.p[k],y.v[k],y.r[k],y.ba[k],y.bg[k])
    a={key:np.stack([s[key] for s in saved]) for key in saved[0]}
    return a,pd.DataFrame(rows),pd.DataFrame(packets),marginal

def decision(a,clock):
    tv=clock.time.to_numpy()[:,None];age=clock.age.to_numpy()[:,None]
    finite=np.isfinite(a['wall'])
    keep=(tv>=60)&(age<=80)&(a['q']<=20)&finite
    good=finite&(a['wall']<=50)&(a['tip']<=20)&(a['centre']<=20)
    return keep,good

def run(dest):
    frames=[];draws=[];allpack=[];summary=[];records=[]
    for motion,(seed,rate) in CONDITIONS.items():
        y,z=create('chain',root=seed,rate=rate)
        if motion=='same':
            np.savez_compressed(dest/'truth.npz',**vars(y))
            np.savez_compressed(dest/'sensors.npz',**vars(z))
        for scene in ['loss','clear']:
            for mode in MODES:
                for w in (WINDOWS[:1] if mode=='off' else WINDOWS):
                    a,clock,events,nees=one(scene,mode,w,y,z)
                    label=dict(set=motion,scene=scene,mode=mode,window=10*w)
                    keep,good=decision(a,clock)
                    if motion=='same':
                        allpack.append(events.assign(**label))
                        frames.append(clock.assign(**label,mean_tip=a['tip'].mean(1),med_tip=np.median(a['tip'],axis=1),
                            mean_q=a['q'].mean(1),wall_med=np.nanmedian(a['wall'],axis=1),kept=keep.sum(1),
                            bad=(keep&~good).sum(1),any_miss=(~good).sum(1)))
                        np.savez_compressed(dest/(scene+'-'+mode+'-'+str(w*10)+'.npz'),**a,keep=keep,good=good)
                    window=slice(START-1,END-1);after=slice(END-1,None)
                    peaks=a['tip'][window].max(0);total=a['tip'].max(0);after_peak=a['tip'][after].max(0)
                    if mode=='off':
                        reference=peaks;free=total;full=a
                    if w==min(WINDOWS):
                        for key in full:np.testing.assert_array_equal(a[key],full[key])
                    op=events.query("channel!='u'")
                    assert (op.status=='admitted').all()
                    rx=events.query("channel=='u'")
                    count=int((rx.status=='admitted').sum())
                    assert len(rx)==(0 if mode=='off' else 20)
                    assert count==(0 if mode=='off' else sum(k<=w for k in SCHEDULE))
                    assert np.isfinite(a['tip']).all()
                    current=paired(peaks,reference);entire=paired(total,free)
                    flags=keep&~good
                    row=dict(**label,received=len(rx),admitted=count,dropped=len(rx)-count,predictions=T+clock.replay.sum(),
                        evaluated_links=clock.evaluations.sum(),max_retained=clock.states.max(),
                        mean_peak=peaks.mean(),median_peak=np.median(peaks),p95_peak=quant(peaks),worst=peaks.max(),
                        tip_pass=int((peaks<=20).sum()),full_median=np.median(total),full_worst=total.max(),
                        post_median=np.median(after_peak),post_worst=after_peak.max(),mean_final_nees=nees.mean(),
                        gap_velocity_mm_s=np.median(a['v'][END-2]),gap_accel_mm_s2=np.median(a['accel'][END-2]),
                        gap_gyro_deg_s=np.median(a['gyro'][END-2]),wall_invalid=np.count_nonzero(~np.isfinite(a['wall'])),
                        slots=keep.size,after_warmup=keep[5:].size,issued=keep.sum(),wrong=flags.sum(),
                        wrong_after=flags[after].sum(),tip_over=(a['tip']>20).sum(),wall_over=(a['wall']>50).sum(),
                        usable=(good&keep).sum(),**current,full_delta=entire['delta'],full_better=entire['better'])
                    summary.append(row)
                    draws.append(pd.DataFrame(dict(draw=range(32),tip_peak=peaks,full_peak=total,post_peak=after_peak,
                        peak_delta=peaks-reference,nees=nees,issued=keep.sum(0),wrong=flags.sum(0),bad_after=flags[after].sum(0))).assign(**label))
                    print(motion,scene,mode,w,'RF',count,'median',round(row['median_peak'],3),'sent',int(keep.sum()),'wrong',int(flags.sum()),flush=True)
    for name,parts in [('time',frames),('draws',draws),('messages',allpack)]:
        pd.concat(parts,ignore_index=True).to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    df=pd.DataFrame(summary);df.to_csv(dest/'summary.csv',index=False,float_format='%.12g')
    assert len(df)==114 and len(draws)==114
    print(df.query("scene=='loss' and window==280")[['set','mode','median_peak','delta','lo','hi','better','issued','wrong']])

def isolate(dest):
    """Clone the no-radio posterior just before the burst would arrive.
    One branch receives its actual ranges and replays. The other has the same optics and no radio.
    """
    ledger=[]
    for motion,(seed,rate) in CONDITIONS.items():
        y,z=create('chain',root=seed,rate=rate)
        for scene in ('loss','clear'):
            cfg,msgs=study(z,scene,'off')
            packets=grouped(msgs)
            ref=initial(z,50,cfg)
            branch=defaultdict(list)
            for s,h in itertools.product([150,250,340],[5,10,20,35,50]):
                branch[s+h].append((s,h))
            for k,u in enumerate(z.imu,1):
                saved=copy.deepcopy(ref) if k in branch else None
                x,*_=ref.tick(k,u,packets[k]);before=errors(x,u,y,k) if saved is not None else None
                for s,h in branch.get(k,[]):
                    for mode in ('ranges','biased','gate'):
                        test=copy.deepcopy(saved)
                        test.hard=mode=='gate'
                        zi=z.range_m[s].copy()
                        if mode!='ranges':zi[:,[0,4]]+=.45
                        x,d,n,ne,gate=test.tick(k,u,[*packets[k],Packet(s,'u',zi)])
                        assert n==h and ne==9 and d[-1]==(s,'u','admitted')
                        after=errors(x,u,y,k)
                        row=dict(draw=range(32),rejected=gate[s])
                        for key in after:
                            row['before_'+key]=before[key]
                            row['after_'+key]=after[key]
                            row['delta_'+key]=after[key]-before[key]
                        ledger.append(pd.DataFrame(row).assign(set=motion,scene=scene,mode=mode,capture=s*10,lag=h*10,receipt=k*10))
    d=pd.concat(ledger,ignore_index=True);assert len(d)==8640
    d.to_csv(dest/'burst-draws.csv',index=False,float_format='%.12g')
    rows=[]
    for ix,v in d.groupby(['set','scene','mode','capture','lag','receipt']):
        q=dict(zip(['set','scene','mode','capture','lag','receipt'],ix))
        q.update(paired(v.after_tip.values,v.before_tip.values))
        for name in ('tip','wall','centre','v','gyro','accel','attitude','q'):
            q['med_before_'+name]=v['before_'+name].median()
            q['med_after_'+name]=v['after_'+name].median()
            q['med_delta_'+name]=v['delta_'+name].median()
        q.update(rejected=v.rejected.sum(),made_good=((v.before_tip>20)&(v.after_tip<=20)).sum(),
                 made_bad=((v.before_tip<=20)&(v.after_tip>20)).sum())
        rows.append(q)
    pd.DataFrame(rows).to_csv(dest/'bursts.csv',index=False,float_format='%.12g')
    print('Single packet comparisons',len(rows))

if __name__=='__main__':
    import shutil,datetime
    dest=ROOT/'runs'/sys.argv[1]
    assert sys.argv[1].startswith('RT-') and sys.argv[1].replace('-','').isalnum()
    dest.mkdir(exist_ok=False)
    code=dest/'source';code.mkdir()
    for p in [*Path(__file__).parent.glob('*.py'),Path(__file__).with_name('design.md'),
              *[ROOT/'src'/v for v in ['common.py','navigation.py','sqrt_filter.py','synthetic.py']]]:
        shutil.copyfile(p,code/p.name)
    dump(dest/'config.json',dict(seeds=CONDITIONS,window_ms=np.array(WINDOWS)*10,synthetic_uwb_lags_ms=np.array(SCHEDULE)*10,
          paired_bootstrap_seed=7802,bootstraps=len(BOOTS),elapsed_unit='ms',scale='SI internally, mm, degrees, mm/s and mm/s² in tables',
          status='synthetic. No observed transport latencies.',start=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    run(dest);isolate(dest)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
