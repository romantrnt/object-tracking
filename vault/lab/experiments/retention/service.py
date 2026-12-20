"""One real Python service path with synthetic arrival and display clocks, no hardware latency claims."""
import datetime,platform,time,itertools,sys,shutil
from pathlib import Path
import numpy as np
import pandas as pd
from common import ROOT,TIP,hit,norm,sha,dump
from synthetic import create
from receiver import render
from fixtures import study,grouped,initial,T,WINDOWS
ORDER=6894
SEED=6319
CONFIG=[(s,m,w) for s in ['loss','clear'] for m in ['off','ranges','gate'] for w in ((2,) if m=='off' else WINDOWS)]
def service(y,z,config,rid):
    scene,mode,w=config
    cfg,p=study(z,scene,mode)
    slots=grouped(p);r=initial(z,w,cfg)
    previous=0.;records=[];events=[]
    for tick,u in enumerate(z.imu,1):
        packets=slots[tick]
        start=time.perf_counter_ns()
        x,out,depth,count,gate=r.tick(tick,u,packets)
        tip,q,uv=render(x,u)
        age=10*(tick-r.last_optical) if r.last_optical is not None else np.inf
        issue=bool(tick>5 and age<=80 and q[0]<=.020 and np.isfinite(uv[0]).all())
        end=time.perf_counter_ns()
        # Offline FIFO replay. Gap between CPU calls (scoring, file I/O) does not consume queue time.
        t=tick*10;cost=(end-start)/1e6
        begin=max(float(t),previous);done=begin+cost
        previous=done
        ontime=done<=t+10.
        truth=hit(y.p[tick+3]+y.r[tick+3]@TIP,y.r[tick+3,:,1])
        good=norm(uv[0]-truth)<=.05 and norm(tip[0]-(y.p[tick]+y.r[tick]@TIP))<=.020 and norm(x.p[0]-y.p[tick])<=.020
        records.append((rid,scene,mode,w*10,t,len(packets),depth,count,cost,begin-t,done-t,
                       int(issue),int(ontime),int(good),int(ontime and issue),int(ontime and issue and not good),
                       age if np.isfinite(age) else np.nan))
        for s,c,status in out:
            # Each batch finishes once. Do not count a missed request as a delayed-but-visible frame.
            events.append((rid,scene,mode,w*10,t,c,s*10,status,cost,done-s*10,t+30-s*10 if ontime and issue and status=='admitted' else np.nan))
    return records,events
def stats(d,cols):
    values={}
    for k in cols:
        a=d[k].dropna()
        for prob,name in [(.5,'p50'),(.95,'p95'),(.99,'p99'),(1.,'max')]:
            values[name+'_'+k]=np.quantile(a,prob,method='inverted_cdf') if len(a) else np.nan
    return values
def measure(dest):
    code=dest/'source';code.mkdir()
    for p in [Path(__file__),Path(__file__).with_name('fixtures.py'),Path(__file__).with_name('receiver.py'),
              *[ROOT/'src'/v for v in ['common.py','navigation.py','sqrt_filter.py','synthetic.py']]]:
        shutil.copyfile(p,code/p.name)
    y,z=create('chain',n=1,root=SEED)
    for row in [('clear','gate',28),('loss','ranges',28)]:service(y,z,row,-1)
    rng=np.random.default_rng(ORDER)
    perm=[list(rng.permutation(len(CONFIG))) for _ in range(2)]
    orders=[perm[0],perm[0][::-1],perm[1],perm[1][::-1]]
    dump(dest/'config.json',dict(date=datetime.datetime.now(datetime.timezone.utc).isoformat(),draw=0,root=SEED,
         python=platform.python_version(),numpy=np.__version__,clock='perf_counter_ns',order_seed=ORDER,
         plans=CONFIG,orders=orders,grid_ms=10,forecast_ms=30,service_budget_ms=10,
         scope='tick, replay, render, release check. No serialization, arrival transport, IPC, GPU, display or scoring cost.'))
    rec=[];packets=[]
    for idx,indices in enumerate(orders):
        start=time.perf_counter()
        for i in indices:
            a,b=service(y,z,CONFIG[i],idx)
            rec.extend(a);packets.extend(b)
        print(idx,len(rec),time.perf_counter()-start,flush=True)
    keys='scene mode window_ms'.split()
    d=pd.DataFrame(rec,columns='repeat scene mode window_ms pose_ms arrived replay links service_ms queue_ms finish_ms candidate ontime good issued wrong optical_age_ms'.split())
    e=pd.DataFrame(packets,columns='repeat scene mode window_ms receipt_ms sensor capture_ms status service_ms capture_finish_ms capture_slot_ms'.split())
    assert len(d)==43680 and (d.service_ms>0).all()
    assert (d.issued<=d.candidate).all() and (d.issued<=d.ontime).all()
    assert (d.groupby(keys+['pose_ms'])[['candidate','good','replay','links']].nunique()<=1).all().all()
    rows=[]
    for ix,v in d.groupby(keys):
        rows.append(dict(zip(keys,ix))|dict(requests=len(v),late=int((v.ontime==0).sum()),would_issue=int(v.candidate.sum()),
          deadline_losses=int((v.candidate-v.issued).sum()),issued=int(v.issued.sum()),wrong=int(v.wrong.sum()),
          max_replay=int(v.replay.max()))|stats(v,['service_ms','queue_ms','finish_ms']))
    zrows=[]
    for ix,v in e.groupby(keys+['sensor','status']):
        zrows.append(dict(zip(keys+['sensor','status'],ix))|dict(events=len(v),to_slot=v.capture_slot_ms.count())|
                     stats(v,['service_ms','capture_finish_ms','capture_slot_ms']))
    for k,a in [('ticks',d),('events',e),('cost',pd.DataFrame(rows)),('latency',pd.DataFrame(zrows))]:
        a.to_csv(dest/(k+'.csv'),index=False,float_format='%.12g')
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1]
    if not key.startswith('RT-') or not key.replace('-','').isalnum():raise SystemExit('Choose a new RT- run.')
    out=ROOT/'runs'/key
    out.mkdir(exist_ok=False,parents=True)
    measure(out)
