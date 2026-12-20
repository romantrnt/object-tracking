"""End-to-end paired estimates. Hidden source labels and trajectories reach the evaluator only."""
from pathlib import Path
import gzip,csv,itertools,sys,io,hashlib,shutil
from collections import Counter
from dataclasses import asdict
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import ROOT,sha,dump,hit,TIP,norm,tr
from room import *
from tracker import Dispatcher
from wire import Sink,make,encode,decode
import sqrt_filter as sf

def simulate(cfg,enabled,data,g,measured=None,export=False,frontend=None):
    # State arrays have shape [request, noise draw, ...].
    n=data[A]['imu'].shape[1]
    if cfg.optics=='order':assert n==1,'A noisy ordering decision can differ by draw'
    overlap=merged(g[A],g[B])
    disp=Dispatcher(cfg)
    truth_by_id={};counts=Counter();seq=[0]
    statuses={};costs={};logs=[];channels=[];actions=[]
    trace={};estimates={};messages=io.BytesIO()
    sink=Sink()
    for d in IDS:
        trace[d]=dict(visit=np.zeros(T,int),age=np.full(T,-1,int),cold=np.zeros(T,bool),linked=np.zeros(T,bool),
            received=np.zeros(T,int),wrong=np.zeros(T,int),rf=np.zeros(T,int),expired=np.zeros(T,int),
            event=np.full(T,'absent',dtype='U14'))
        estimates[d]=dict(p=np.full((T,n,3),np.nan),r=np.full((T,n,3,3),np.nan),v=np.full((T,n,3),np.nan),q=np.full((T,n),np.nan))
    for k in range(T):
        t=k*10000
        live={d:visit(cfg.profile,d,k) for d in IDS if d in enabled and visit(cfg.profile,d,k)}
        for d,ep in live.items():
            if ep!=disp.generation[d]:sink.begin(d,ep,t)
        disp.synchronize(k,live)
        frames,consumed=batch(k,list(live),cfg,data,overlap,measured,seq)
        counts.update(consumed)
        for e,source in frames:truth_by_id[e.key]=source
        # The dispatcher receives neither the source label table nor simulator world geometry.
        exposures=[e for e,_ in frames]
        if frontend is not None:exposures=frontend(k,exposures,dict(live))
        scheduled,drops,decisions=disp.receive(k,{d:data[d]['imu'][k] for d in live},exposures)
        for key,reason in drops:counts[truth_by_id[key],reason]+=1
        if export:
            for at,obs in scheduled:
                channels.append((obs.obs,truth_by_id[obs.obs],obs.device,obs.visit,obs.sensor,obs.anchor,obs.stamp,obs.capture*10,at*10))
        for e,kind in decisions:
            origin=truth_by_id[e.obs]
            assigned=e.device
            counts[assigned,kind]+=1
            trc=trace[assigned]
            if kind=='use':
                trc['received'][k]+=1
                if assigned!=origin:trc['wrong'][k]+=1
                if e.sensor=='range':trc['rf'][k]+=1
            elif kind in ('visit','absent','before'):trc['expired'][k]+=1
            if export:logs.append((e.obs,k*10,assigned,kind))
        stream=[]
        for d in IDS:
            trc=trace[d];x=disp.active.get(d)
            reason='absent';p=None;rot=None;o=None
            if x is not None:
                trc['visit'][k]=x.visit
                reason=x.usable()
                if x.last is not None:
                    o=x.last*10000
                    trc['age'][k]=10*(k-x.last)
                if x.current is not None:
                    est=estimates[d]
                    for name in ('p','r','v'):est[name][k]=getattr(x.current,name)
                    est['q'][k]=x.current.tip_sd()
                    p=x.current.p[0];rot=Rotation.from_matrix(x.current.r[0]).as_quat()
                    if reason is None and est['q'][k,0]>.020:reason='uncertain'
            msg=make(d,disp.generation[d],k-disp.first[d],t,o,centre=p,q=rot,reason=reason,
                trigger=d in live,stroke=1)
            trc['event'][k]=msg['status']
            stream.append((d,encode(msg)))
        # Deliberately alternate traversal order so the consumer cannot assume a fixed result index.
        for d,raw in (stream[::-1] if (k%2==0)^cfg.reverse else stream):
            action=sink.receive(d,raw,t)
            if export:
                messages.write(raw)
                actions.append((k*10,d,action,sink.lanes[d].segments))
            expected=decode(raw);seen=sink.view(d,t)
            assert expected['device_id']==seen['device_id']==d and seen['visit']==expected['visit']
            assert action in ('hold','append','start') and seen['status']==expected['status']
            assert (expected['status']=='unavailable')==(seen['pose'] is None)
            if seen['pose'] is not None:assert seen['pose']==expected
            trace[d]['linked'][k]=action=='append'
            if trace[d]['linked'][k]:
                assert k>0 and trace[d]['visit'][k-1]==trace[d]['visit'][k] and trace[d]['event'][k-1]=='current'
    summary={};errors={}
    for d in IDS:
        y=g[d];x=estimates[d];a=trace[d];status=a['event']
        p=x['p'];r=x['r'];tip=p+r@TIP
        wall=hit(tip,r[...,1]);true=y['wall'][:T,None]
        valid=np.isfinite(p[:,:,0])
        ang=np.full((T,n),np.nan)
        ang[valid]=np.rad2deg(norm(sf.log3((tr(r)@y['r'][:T,None])[valid])))
        m=lambda key,v:1000*norm(v-y[key][:T,None])
        centre=m('p',p);dist=m('tip',tip);paper=1000*norm(wall-true)
        axis=np.degrees(np.arccos(np.clip((r[...,1]*y['axis'][:T,None]).sum(-1),-1,1)))
        present=a['visit']>0
        start=np.r_[True,np.diff(a['visit'])!=0]
        base=np.maximum.accumulate(np.where(start,np.arange(T),0))
        first=np.maximum.accumulate(np.where(valid[:,0]&~np.r_[False,valid[:-1,0]&~start[1:]],np.arange(T),0))
        # A valid estimate starts when the first absolute observation is delivered. Acquisition holds 80 ms of captures.
        age=a['age'];idx=np.arange(T)
        first_capture=(first*10-age[first])
        ready=valid&(age[:,None]>=0)&(age[:,None]<=80)&(x['q']<=.020)&((idx*10-age-first_capture)[:,None]>=80)
        current=ready&(age[:,None]<=30);predicted=ready&~current
        assert np.array_equal(ready[:,0],status!='unavailable'),(d,np.flatnonzero(ready[:,0]!=(status!='unavailable'))[:8])
        assert np.array_equal(current[:,0],status=='current')
        assert not (ready&~present[:,None]).any()
        if cfg.optics=='coded' and cfg.codes!='swap':assert not a['wrong'].any()
        good=(centre<=20)&(dist<=20)&(paper<=50)
        errors[d]=dict(centre_mm=centre,tip_mm=dist,angle_deg=ang,axis_deg=axis,wall_mm=paper,
            issued=ready,current=current,predicted=predicted,good=good,wall_valid=np.isfinite(paper))
        cnt=counts
        summary[d]=dict(present=int(present.sum()),camera=cnt[d,'camera'],sweep=cnt[d,'sweep'],radio=cnt[d,'range'],
            expired=int(a['expired'].sum()),wrong_input=int(a['wrong'].sum()),received=int(a['received'].sum()),
            ambiguous=cnt[d,'ambiguous'],transitions=disp.cost[d,'transitions'],
            draw0_segments=sink.lanes[d].segments,draw0_append=int(a['linked'].sum()))
    details=dict(messages=messages.getvalue(),channels=channels,decisions=logs,actions=actions)
    return dict(trace=trace,estimate=estimates,errors=errors,summary=summary,details=details)
def store_run(folder,res,cfg,enabled,signals=False):
    folder.mkdir(parents=True,exist_ok=False)
    dump(folder/'assumptions.json',dict(plan=asdict(cfg),enabled=enabled,summary=res['summary']))
    tabs=[]
    for key,fields in [('channels','observation actual_owner routed_to visit sensor anchor source_us capture_ms receipt_ms'),
                      ('decisions','observation receipt_ms routed_to action'),('actions','time_ms device_id action segment')]:
        pd.DataFrame(res['details'][key],columns=fields.split()).to_csv(folder/(key+'.csv'),index=False)
    (folder/'poses.jsonl.gz').write_bytes(gzip.compress(res['details']['messages'],mtime=0))
    for d in IDS:
        a=res['trace'][d];m=res['errors'][d]
        rec=dict(time_ms=np.arange(0,T*10,10),device_id=d,**a,**{k:v[:,0] for k,v in m.items()})
        tabs.append(pd.DataFrame(rec))
        if signals:np.savez_compressed(folder/(d+'.npz'),**m)
    pd.concat(tabs).to_csv(folder/'timeline.csv',index=False,float_format='%.12g')
def verify():
    data={};g={}
    for d in IDS:data[d],g[d]=samples(d,n=2)
    z=simulate(Experiment('probe',profile='first'),IDS,data,g,export=True)
    print('First',z['summary'])
    q=simulate(Experiment('reorder',profile='first',reverse=True),IDS,data,g)
    for d in IDS:
        for name in z['estimate'][d]:
            np.testing.assert_array_equal(z['estimate'][d][name],q['estimate'][d][name])
    print('Order invariance, both devices, 800 ticks')
    assert z['summary'][B]['expired']>0
if __name__=='__main__':verify()
