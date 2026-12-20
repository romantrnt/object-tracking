"""Measure a serial host path per request. Simulate the downstream deadlines separately.
Optical capture and transport clocks remain assumptions. All observations are synthetic.
"""
from paired import *
from wire import Sink,make,encode,decode
from dataclasses import replace
from time import perf_counter_ns
import json,re,datetime,platform
from scipy.spatial.transform import Rotation
from time import monotonic
ORDER_SEED=520723
def plans():
    for mask in ('clear','mixed'):
        for setting in ('tandem','fast','select'):
            c=Experiment(mask+'-'+setting,mask=mask,budget='common',fast_optics=setting!='tandem',on_demand=setting=='select')
            yield c,IDS
            if setting in ('tandem','select'):
                for d in IDS:yield replace(c,key=c.key+'-'+d),(d,)
    for setting in ('tandem','select'):
        for profile in ('first','second'):
            yield Experiment(profile+'-'+setting,profile=profile,budget='common',fast_optics=setting=='select',on_demand=setting=='select'),IDS
def sequence(c,enabled,data,g):
    seq=[0];common=merged(g[A],g[B])
    all_data=[]
    for k in range(T):
        live={d:visit(c.profile,d,k) for d in IDS if d in enabled and visit(c.profile,d,k)}
        frames,_=batch(k,list(live),c,data,common,None,seq)
        all_data.append((live,{d:data[d]['imu'][k] for d in live},[e for e,_ in frames]))
    return all_data
def message(d,k,live,disp,reason_override=None):
    x=disp.active.get(d)
    why='absent';p=q=o=None
    if x is not None:
        why=x.usable()
        if x.last is not None:o=x.last*10000
        if x.current is not None:
            p=x.current.p[0];q=Rotation.from_matrix(x.current.r[0]).as_quat()
            if x.current.tip_sd()[0]>.020 and why is None:why='uncertain'
    return make(d,disp.generation[d],k-disp.first[d],k*10000,o,centre=p,q=q,
                reason=reason_override or why,trigger=d in live,stroke=1)
def run_config(c,sequence,rep,g):
    disp=Dispatcher(c)
    # A live parser is costed once at the nominal epoch. Queue and release decisions are reconstructed separately.
    parser=Sink();reader=Sink()
    prev=0;records=[];stream=[];costs=[];events=[]
    h=hashlib.sha256()
    for k,(live,imu,observations) in enumerate(sequence):
        t=k*10000
        start=perf_counter_ns()
        new={d:v for d,v in live.items() if disp.generation[d]!=v}
        for d,ep in new.items():parser.begin(d,ep,t)
        disp.synchronize(k,live)
        routed,drop,decisions=disp.receive(k,imu,observations)
        # Change traversal order every other tick.
        order=IDS if k%2 else IDS[::-1]
        encoded={d:encode(message(d,k,live,disp)) for d in order}
        for d,packet in encoded.items():
            parser.receive(d,packet,t)
            parser.view(d,t)
        ns=perf_counter_ns()-start
        duration=(ns+999)//1000
        begin=max(t,prev);prev=begin+duration
        wait=begin-t;finish=prev-t
        deadline=t+10000;late=prev>deadline
        for d,ep in new.items():reader.begin(d,ep,deadline)
        for d,packet in encoded.items():
            z=decode(packet);h.update(packet)
            age=None if z['optical_us'] is None else int(t-z['optical_us'])
            raw=z['status'];present=d in live
            causal=raw!='unavailable'
            if causal:
                e=1000*norm(np.asarray(z['tip_m'])-g[d]['tip'][k])
                p=1000*norm(np.asarray(z['centre_m'])-g[d]['p'][k])
                ok_hit=z['valid']['wall']
                w=1000*norm(np.asarray(z['wall_xz_m'])-g[d]['wall'][k]) if ok_hit else np.inf
                correct=bool(p<=20 and e<=20 and w<=50)
            else:e=p=w=None;correct=False
            # A separate deadline guard emits explicit unavailable records instead of stale geometry.
            # Assess at the fixed consumption epoch, preserving pose_us as the requested epoch.
            too_old=causal and age+10000>(30000 if raw=='current' else 80000)
            refused=(late or too_old) and present
            sent=encode(message(d,k,live,disp,'late')) if refused else packet
            action=reader.receive(d,sent,deadline)
            observed=reader.view(d,deadline)
            assert observed['device_id']==d and observed['visit']==z['visit']
            assert observed['status']==('unavailable' if refused else raw)
            use=observed['status']=='current'
            assert not use or (age<=20000 and not late)
            issued=observed['status']!='unavailable'
            if rep==0:stream.append(sent)
            horizon=10000+age if issued else None
            records.append((rep,c.key,k,d,z['visit'],int(present),raw,observed['status'],age,horizon,
               int(present and raw=='current'),int(raw=='current' and not too_old),int(use),int(issued),
               int(issued and not correct),int(use and not correct),int(refused and too_old),int(refused and late),
               int(action=='start'),p,e,w))
        for e,decision in decisions:
            events.append((rep,c.key,k,e.device,e.sensor,decision,(k-e.capture)*10,(prev-10000*e.capture)/1000))
        costs.append((rep,c.key,k,len(live),len(decisions),ns/1e6,wait/1000,finish/1000,int(late)))
    return records,costs,events,b''.join(stream),h.hexdigest()
def quart(a):
    return dict(zip(('p50','p95','p99','max'),np.quantile(a,[.50,.95,.99,1.],method='inverted_cdf')))
def main(dest,repeats=4):
    configs=list(plans());sig={};g={}
    for d in IDS:sig[d],g[d]=samples(d,n=1)
    series={c.key:sequence(c,enabled,sig,g) for c,enabled in configs}
    test=configs[0][0];run_config(test,series[test.key][:120],-1,g)
    rng=np.random.default_rng(ORDER_SEED);perms=[rng.permutation(len(configs)).tolist() for _ in range((repeats+1)//2)]
    orders=[r for z in perms for r in (z,list(reversed(z)))][:repeats]
    dump(dest/'assumptions.json',dict(started=datetime.datetime.now(datetime.timezone.utc).isoformat(),python=platform.python_version(),
        draw=0,noise=ROOT_NOISE,order_seed=ORDER_SEED,orders=orders,scenarios=[dict(**asdict(c),enabled=ids) for c,ids in configs],
        service='dispatcher, two histories if present, serialization, nominal validation of two messages. Exclude sensor, transport, scoring, guard and display. One serial worker.',
        delivery='simulated guard at t+10ms. Current if still fresh, else unavailable. No interpolation to a display.',
        fast_optics='Both optical services delivered after 10 ms. Nominal is 10/20 ms for the camera and 20 ms per sweep.',
        selective='Ignore arriving ranges under optical age <=40 ms evaluated before ingestion. Same air traffic.'))
    src=dest/'source';src.mkdir()
    for p in [*Path(__file__).parent.glob('*.py'),ROOT/'src/common.py',ROOT/'src/sqrt_filter.py']:
        shutil.copy(p,src/p.name)
    start=monotonic();h={};rec=[];ticks=[];ev=[]
    for rep,order in enumerate(orders):
        for i in order:
            c,_=configs[i]
            r,b,a,wire,digest=run_config(c,series[c.key],rep,g)
            rec.extend(r);ticks.extend(b);ev.extend(a)
            if rep==0:
                h[c.key]=digest
                if c.key in ('clear-tandem','clear-select','mixed-select','first-select','second-select'):
                    (dest/(c.key+'.jsonl.gz')).write_bytes(gzip.compress(wire,mtime=0))
            assert h[c.key]==digest
            print(rep,c.key,round(monotonic()-start,1),sum(x[-1] for x in b),flush=True)
    dump(dest/'digests.json',h)
    details=pd.DataFrame(rec,columns='repeat plan tick device_id visit present producer consumer age_us use_age_us current candidate delivered available wrong wrong_current old late starts centre_mm tip_mm wall_mm'.split())
    ts=pd.DataFrame(ticks,columns='repeat plan tick devices decisions service_ms wait_ms finish_ms late'.split())
    sensors=pd.DataFrame(ev,columns='repeat plan tick device_id source decision arrival_ms finish_ms'.split())
    for name,frame in [('reader',details),('ticks',ts),('events',sensors)]:
        frame.to_csv(dest/(name+'.csv.gz'),index=False,float_format='%.12g',compression={'method':'gzip','mtime':0})
    totals=details.groupby(['plan','device_id'])['present current candidate delivered available wrong wrong_current old late starts'.split()].sum()
    totals.to_csv(dest/'delivery.csv')
    j=details.groupby(['plan','repeat','tick'])[['present','current','candidate','delivered','available']].min().groupby('plan').sum()
    j.to_csv(dest/'joint.csv')
    def summary(x,cols):
        return {f'{p}_{col}':v for col in cols for p,v in quart(x[col]).items()}
    rows=[]
    for key,x in ts.groupby('plan'):
        assert len(x)==T*repeats
        rows.append(dict(plan=key,requests=len(x),late=x.late.sum(),**summary(x,['service_ms','wait_ms','finish_ms'])))
    pd.DataFrame(rows).to_csv(dest/'latency.csv',index=False,float_format='%.12g')
    pd.DataFrame([dict(plan=k,source=s,decision=a,n=len(x),**summary(x,['arrival_ms','finish_ms']))
       for (k,s,a),x in sensors.groupby(['plan','source','decision'])]).to_csv(dest/'packet-cost.csv',index=False,float_format='%.12g')
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('DT-[a-zA-Z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    main(dest)
