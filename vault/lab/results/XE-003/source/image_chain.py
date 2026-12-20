"""A paired, causal comparison using actual decoded poses and recorded service times.
Synthetic input pixels. Consumer checks address, visit and status on every simulated tick.
"""
from render import *
from cue_pair import since
from dataclasses import dataclass
from common import get,sha
from tracker import W
import math
def find_run(key):
    assert re.fullmatch('[A-Z]+-[A-Za-z0-9-]+',key)
    src=ROOT/'runs'/key
    if not src.is_dir():src=ROOT/'results'/key
    for name,expect in get(src/'manifest.json').items():assert sha(src/name)==expect,name
    return src
@dataclass(frozen=True)
class Policy:
    case:str='room'
    method:str='photo'
    cost:str='serial'
    sweep:bool=True
    mask:str='mixed'
    profile:str='both'
    order:str='forward'
    devices:tuple=IDS
    @property
    def label(self):
        suffix=('dual' if self.sweep else 'camera')+'-'+self.mask+'-'+self.profile
        if self.devices!=IDS:suffix+='-'+self.devices[0]
        return '-'.join([self.case,self.method,self.cost,suffix]+(['rev'] if self.order=='reverse' else []))
def plans():
    for mask in ('clear','mixed'):
        for sweep in [True,False]:
            base=Policy(mask=mask,sweep=sweep)
            for alg in ['proxy','native','photo']:
                yield replace(base,method=alg,cost='fixed')
            for alg in ['native','photo']:
                yield replace(base,method=alg)
                yield replace(base,method=alg,cost='parallel')
            yield replace(base,method='photo',cost='uncropped')
            if sweep:yield replace(base,method='off',cost='none')
            if mask=='clear':
                for d in IDS:yield replace(base,devices=(d,))
            if mask=='mixed':
                for case in ('soft','drag','late','jpeg','plain'):yield replace(base,case=case)
    for profile in ('first','second','alternate','joint'):
        c=Policy(profile=profile,mask='clear')
        yield c
        if profile in ('first','second'):
            yield replace(c,order='reverse')
            survivor=A if profile=='first' else B
            yield replace(c,devices=(survivor,))
    for profile in ('first','second'):yield Policy(profile=profile,mask='mixed')
def worker_plans():
    for mask in ('clear','mixed'):
        for cost in ('serial','parallel','slot10','slot20'):
            p=Policy(mask=mask,cost=cost)
            yield p
            for d in IDS:yield replace(p,devices=(d,))
            if cost=='parallel':yield replace(p,sweep=False)
        for profile in ('first','second','alternate','joint'):
            p=Policy(mask=mask,cost='parallel',profile=profile)
            yield p
            if profile in ('first','second'):
                yield replace(p,order='reverse')
                yield replace(p,cost='slot10')
                yield replace(p,cost='slot20')
                yield replace(p,devices=(A if profile=='first' else B,))
        for case in ('soft','drag','late','jpeg','plain'):
            yield Policy(mask=mask,cost='parallel',case=case)
def width_plans(holdout):
    # Pair each optical model with the same reference delay and the measured trace.
    for mask in ('clear','mixed'):
        for method in ('photo','locked','iso','axes','iso_check','axes_check'):
            for case in (('room',) if holdout else ('room','plain','drag','soft','late','jpeg')):
                for cost in ('fixed','parallel'):
                    yield Policy(case=case,method=method,cost=cost,mask=mask)
            if method in ('locked','iso_check','axes_check'):continue
            p=Policy(cost='parallel',method=method,mask=mask)
            for d in IDS:yield replace(p,devices=(d,))
            for profile in ('first','second','alternate','joint'):
                yield replace(p,profile=profile)
                if profile in ('first','second'):yield replace(p,profile=profile,order='reverse')
            yield replace(p,sweep=False)
class Bank:
    def __init__(self,key):
        q=find_run(key);u=get(q/'setup.json')
        self.phase=u['phase'];self.width='holdout' in u
        assert self.phase==(61 if u.get('holdout') else 17)
        self.sparse=bool(u.get('probe',False))
        self.data={};self.cost={}
        self.sig=sha(q/'manifest.json')
        # This is the only table access. Do not even load reference geometry or errors.
        cols=['case','tick','device_id','method','pose']+['p'+str(i) for i in range(3)]+['q'+str(i) for i in range(4)]
        if self.width:cols.append('reject') # image-only appearance flag
        tab=pd.read_csv(q/'poses.csv.gz',usecols=cols)
        for r in tab[tab.pose].itertuples(index=False):
            key=(r.case,r.method,r.tick,r.device_id)
            assert key not in self.data and r.device_id in IDS
            self.data[key]=(np.array([r.p0,r.p1,r.p2]),Rotation.from_quat([r.q0,r.q1,r.q2,r.q3]).as_matrix())
            if self.width and not r.reject:
                self.data[(r.case,r.method+'_check',r.tick,r.device_id)]=self.data[key]
        costs=pd.read_csv(q/'latency.csv')
        for r in costs.itertuples(index=False):
            value={'parallel':r.parallel_ms}
            if self.width:self.cost[(r.case,r.method+'_check',r.tick)]=value
            else:value['serial']=r.serial_ms
            self.cost[(r.case,r.method,r.tick)]=value
class Camera:
    def __init__(self,policy,banks,n):
        self.p=policy;self.input=banks[policy.cost=='uncropped'];self.n=n
        self.next_free=0.;self.jobs=[];self.count=Counter()
    def __call__(self,k,items,live):
        p=self.p
        if k%4!=2 or not live or p.method=='proxy':return items
        if p.method=='off':return [r for r in items if r.sensor!='camera']
        case=p.case if len(live)==2 else 'solo'+next(iter(live))[-2:]
        # Each recorded stereo job is charged even if its observation is then masked.
        # No serial worker, and no camera memory, is reset on a departure.
        if p.cost=='fixed':
            work=8.;wait=0.;lag=1
        else:
            mode='serial' if p.cost=='uncropped' else p.cost
            if mode.startswith('slot'):mode='parallel'
            if self.input.sparse and (case,p.method,k) not in self.input.cost:
                # Sparse test frames contain no camera call at omitted ticks.
                return [r for r in items if r.sensor!='camera']
            work=self.input.cost[case,p.method,k][mode]
            wait=max(0.,self.next_free-k*10.);self.next_free=k*10.+wait+work
            lag=int(math.ceil((wait+work+2.)/10.))
        self.jobs.append(dict(plan=p.label,tick=k,case=case,work_ms=work,wait_ms=wait,arrival_ms=work+wait+2.,
                 available_ticks=lag,over_replay=int(lag>W)))
        raw=[r for r in items if r.sensor!='camera']
        # Camera entries are exposure slots with an imposed visibility mask. Their simulated
        # poses are never inspected. A decoded device key has to exist independently in the bank.
        if p.cost in ('slot10','slot20'):
            bound=1 if p.cost=='slot10' else 2
            self.jobs[-1].update(late=int(lag>bound),release_ticks=bound)
            if lag>bound:return raw
            lag=bound
        slots={identify(e.pattern):e for e in items if e.sensor=='camera'}
        for d in (IDS if p.order=='forward' else IDS[::-1]):
            if d not in slots:continue
            key=(case,p.method,k,d)
            if key not in self.input.data:continue
            v=self.input.data[key]
            data=tuple(np.broadcast_to(y,(self.n,*y.shape)) for y in v)
            raw.append(replace(slots[d],value=data,pattern=SYMBOL[key[-1]],camera_delay_ticks=lag))
            self.count[d]+=1
        return raw
def intervals(active,ok,age,report):
    total=int(active.sum());x=ok&active
    missed=np.flatnonzero(~x&active)
    stretches=np.split(missed,np.flatnonzero(np.diff(missed)!=1)+1)
    report.update(present=total,issued=int(x.sum()),withheld=total-int(x.sum()),longest_gap_ms=10*max(map(len,stretches)))
    for h in (50,95,99):
        report['age_p'+str(h)]=np.percentile(age[x],h,method='inverted_cdf') if x.any() else np.nan
def score(p,z,data,g,n):
    scores=[];detail=[];recovery=[];both={}
    for d in p.devices:
        tr=z['trace'][d];x=z['estimate'][d];epoch=tr['visit']
        use,_,_=selected(z,d,1)
        live=np.r_[epoch[1:]>0,False];same=live&(epoch==np.r_[epoch[1:],0])
        age=tr['age']+10
        preview=z['errors'][d]['issued']&same[:,None]&(age[:,None]<=80)
        assert np.array_equal(use,preview&(age[:,None]<=30))
        pen,rot=predict(x,data[d]['imu'],1)
        ok,errors,geom=pose_score(pen,rot,g[d],1)
        visible=live&np.r_[[not blocked(k,d,p.mask) for k in range(1,T)],False]
        rules={'current':use,'preview':preview,'guard':use&(since(use)>=2)&(x['q']<=.007)}
        for rule,accept in rules.items():
            assert not (accept&~live[:,None]).any()
            both[d,rule]=accept,ok,live
            for j in range(n):
                mask=accept[:,j];bad=mask&~ok[:,j]
                r=dict(plan=p.label,device_id=d,rule=rule,draw=j,wrong=int(bad.sum()),good=int((mask&ok[:,j]).sum()),
                       bad_centre=int((mask&~(errors[0][:,j]<=20)).sum()),bad_tip=int((mask&~(errors[1][:,j]<=20)).sum()),
                       bad_wall=int((mask&~(errors[2][:,j]<=50)).sum()),lost_wall=int((mask&~np.isfinite(errors[2][:,j])).sum()))
                intervals(live,mask,age,r)
                for name,vals in zip(('centre_mm','tip_mm','wall_mm','axis_deg'),errors):
                    w=vals[mask,j];w=w[np.isfinite(w)]
                    for a in (50,95,99,100):r[name+'_p'+str(a)]=np.percentile(w,a,method='inverted_cdf') if len(w) else np.nan
                assert r['issued']==r['wrong']+r['good']
                scores.append(r)
        for i in np.flatnonzero(visible&~np.r_[False,visible[:-1]]):
            end=next((k for k in range(i+1,T) if not visible[k]),T)
            for j in range(n):
                def first(a):
                    ii=np.flatnonzero(a[i:end,j])
                    return 10*int(ii[0]) if len(ii) else np.nan
                recovery.append(dict(plan=p.label,device_id=d,draw=j,start=(i+1)*10,duration=(end-i)*10,
                     current=first(use),correct=first(use&ok),guard=first(rules['guard']),correct_guard=first(rules['guard']&ok)))
        status=np.where(~preview[:,0],'unavailable',np.where(use[:,0],'current','predicted'))
        detail.append(pd.DataFrame(dict(plan=p.label,device_id=d,display_ms=10*np.arange(1,T),active=live[:-1],
               visit=epoch[1:],age_ms=np.where(tr['age'][:-1]<0,-1,age[:-1]),status=status[:-1],correct=ok[:-1,0]&preview[:-1,0],
               tip_mm=errors[1][:-1,0],centre_mm=errors[0][:-1,0],wall_mm=errors[2][:-1,0],guard=rules['guard'][:-1,0])))
    out=[]
    if p.devices==IDS:
        for rule in rules:
            (a,h,c),(b,i,d)=[both[q,rule] for q in IDS]
            eligible=(c&d)[:,None]
            mask=eligible&a&b
            out.append(dict(plan=p.label,rule=rule,both_present=int(eligible.sum())*n,both_available=int(mask.sum()),
                            both_good=int((mask&h&i).sum()),any_bad=int((mask&~(h&i)).sum())))
    return scores,detail,recovery,out
def write(out,name,rows):
    pd.DataFrame(rows).to_csv(out/name,index=False,float_format='%.11g',compression=dict(method='gzip',compresslevel=5,mtime=0) if name.endswith('.gz') else None)
def main(keys,key,probe,worker=False,width=False):
    assert re.fullmatch('XE-[A-Za-z0-9-]+',key)
    banks=[Bank(k) for k in keys]
    if worker:
        assert len(keys)==1
        meta=get(find_run(keys[0])/'setup.json')
        assert meta['workers']==2 and bool(meta['probe'])==probe
    if width:
        assert worker and banks[0].width
        work=list(width_plans(meta['holdout']))
    else:
        assert all(not b.width for b in banks)
        work=list(worker_plans() if worker else plans())
    phase=banks[0].phase;assert all(b.phase==phase for b in banks)
    assert len(set(p.label for p in work))==len(work)
    if width and probe:
        work=[Policy(method=m,cost='parallel') for m in ['photo','locked','iso','axes','iso_check','axes_check']]
    elif worker and probe:
        work=[Policy(cost=m) for m in ('serial','parallel','slot10','slot20')]
    elif probe:work=[Policy(cost='fixed'),Policy(sweep=False,cost='uncropped'),Policy(profile='first',cost='fixed'),Policy(profile='first',cost='fixed',order='reverse')]
    n=2 if probe else 32
    inp={d:samples(d,n=n,shift=phase) for d in IDS}
    raw={d:v[0] for d,v in inp.items()}
    g={d:v[1] for d,v in inp.items()}
    out=ROOT/'runs'/key;out.mkdir(exist_ok=False,parents=True)
    dump(out/'setup.json',dict(inputs={s:b.sig for s,b in zip(keys,banks)},seed=ROOT_NOISE,draws=n,shift=phase,policies=[asdict(p) for p in work],
        start=datetime.datetime.now(datetime.timezone.utc).isoformat(),exposures='A 40 ms stereo cadence. Pre-rendered shared images, both devices or either alone according to visit state. Mixed mask removes observations after reading.',
        timings=('Two lens workers. Use measured stereo execution plus 2 ms transfer or a matched 8 + 2 ms constant. Round up to the receiver tick and allow one more 10 ms display interval. _check drops full poses for either width limit or either RMS above 24 levels.' if width else 'Measured service on one and two workers. One FIFO of stereo jobs plus 2 ms transport and an assumed 10 ms receiver-to-display step. Slot10 and slot20 hold completed camera results until that offset from capture, discarding late completions. Work still consumes capacity.' if worker else 'Stereo work charged every request, then 2 ms transport, round up to a 10 ms tick. Parallel uses the slower lens service plus both solves. One CPU filter tick to predicted presentation is hypothetical.'),
        safety='The wire stream is the producer at tick k. Display scores use prediction to k+1, cancellation on departures, and a new evidence age. Preview includes current and predicted. Only current or a stricter guard is evaluated for ink.',
        coverage='Present at each display tick 1 through 799. Current requires at most 30 ms of age. Preview requires at most 80 ms. Guard requires 20 ms continuous eligibility and 7 mm nominal tip SD. Diagnostic errors remain internal.',
        limitations='Shared image sequence across all inertial and radio draws. Synthetic, clean registry and extrinsics. The sweep is a pose service with independent Gaussian noise. The filter noise scale stays at the proxy value.'))
    elapsed=time.monotonic()
    scores=[];display=[];recovery=[];jobs=[];audit=[];joint=[];streams={}
    archive=['room-photo-serial-dual-clear-'+q for q in ('both','first','second','alternate','joint')]
    archive+=['room-photo-serial-dual-mixed-both','room-photo-fixed-dual-mixed-both','room-native-serial-dual-mixed-both']
    if worker:
        archive=['room-photo-parallel-dual-'+m+'-'+q for m in ('clear','mixed') for q in ('both','first','second','alternate','joint')]
    if width:
        archive=['room-'+method+'-parallel-dual-'+m+'-'+q for method in ('iso','axes') for m in ('clear','mixed') for q in ('both','first','second')]
    for i,p in enumerate(work):
        cfg=Experiment(p.label,budget='common',mask=p.mask,profile=p.profile,blind_sweep=not p.sweep,
                    fast_optics=True,on_demand=True,reverse=p.order=='reverse')
        ingress=Camera(p,banks,n)
        z=simulate(cfg,p.devices,raw,g,export=True,frontend=ingress)
        if p.label in archive:store_run(out/p.label,z,cfg,p.devices)
        signature={}
        for d in p.devices:
            assert z['summary'][d]['wrong_input']==0
            hh=hashlib.sha256()
            for arr in z['estimate'][d].values():hh.update(np.ascontiguousarray(arr))
            signature[d]=hh.hexdigest()
            audit.append(dict(plan=p.label,device_id=d,sha_states=signature[d],camera_supplied=ingress.count[d] if p.method!='proxy' else z['summary'][d]['camera'],
                      visit_rejected=z['summary'][d]['expired'],wrong_route=z['summary'][d]['wrong_input'],jobs=len(ingress.jobs)))
        if p.order=='reverse':assert streams[replace(p,order='forward').label]==signature
        streams[p.label]=signature
        a,b,c,j=score(p,z,raw,g,n)
        scores+=a;display+=b;recovery+=c;joint+=j;jobs+=ingress.jobs
        x=[r for r in a if r['rule']=='current']
        print(i+1,len(work),p.label,sum(r['issued'] for r in x),sum(r['wrong'] for r in x),'elapsed',round(time.monotonic()-elapsed,1),flush=True)
    table=pd.DataFrame(scores)
    group=table.groupby(['plan','device_id','rule'])
    summary=group[['present','issued','good','wrong','withheld','bad_centre','bad_tip','bad_wall','lost_wall']].sum()
    for name in ('age_p50','age_p95','age_p99','tip_mm_p95','wall_mm_p95','longest_gap_ms'):
        summary['median_'+name]=group[name].median()
    for name,data in [('draws.csv.gz',table),('counts.csv',summary.reset_index()),('recovery.csv',recovery),
         ('presentation.csv.gz',pd.concat(display,ignore_index=True)),('jobs.csv',jobs),('joint.csv',joint),('route.csv',audit)]:
        write(out,name,data)
    src=out/'source';src.mkdir()
    for name in ('image_chain.py','room.py','paired.py','render.py','tracker.py','wire.py','test_epoch.py'):
        shutil.copyfile(Path(__file__).with_name(name),src/name)
    dump(out/'manifest.json',{str(f.relative_to(out)):sha(f) for f in sorted(out.rglob('*')) if f.is_file()})
    print('Sealed',key,sha(out/'manifest.json'))
if __name__=='__main__':
    if '--width' in sys.argv:main([sys.argv[1]],sys.argv[2],'--probe' in sys.argv,True,True)
    elif '--workers' in sys.argv:main([sys.argv[1]],sys.argv[2],'--probe' in sys.argv,True)
    else:main(sys.argv[1:3],sys.argv[3],'--probe' in sys.argv)
