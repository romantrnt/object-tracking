"""Stereo solutions and an audit trail from camera inputs to all requested wall samples."""
from measure import ROOT,Path,sys,IDS,json,pd,np,re,sha,shutil,time,Rotation,defaultdict,truth,extract,stereo,norm,verify,get,dump,datetime,square,difference,camera
METHODS=('native','edge','photo')
def source(name):
    assert re.fullmatch('[A-Z]{2,3}-[A-Za-z0-9-]+',name)
    src=ROOT/'runs'/name
    if not src.exists():src=ROOT/'results'/name
    for f,h in get(src/'manifest.json').items():assert sha(src/f)==h,f
    return src
def start(name,prefix):
    assert __debug__ and re.fullmatch(prefix+'-[A-Za-z0-9-]+',name)
    dest=ROOT/'runs'/name;dest.mkdir(parents=True,exist_ok=False)
    return dest
def seal(out,meta,files):
    dump(out/'setup.json',{**meta,'run_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    for f in files:shutil.copyfile(Path(__file__).with_name(f),out/f)
    dump(out/'manifest.json',{str(f.relative_to(out)):sha(f) for f in sorted(out.rglob('*')) if f.is_file()})
    print('Sealed',out.name,sha(out/'manifest.json'),flush=True)
def write(out,table,name):
    pd.DataFrame(table).to_csv(out/name,index=False,float_format='%.14g',compression=dict(method='gzip',mtime=0,compresslevel=5) if name.endswith('.gz') else None)
def solve(data,frames,setup,methods):
    # A fixed register, including when one target is missing. Never assign by nearest projection.
    ticks=setup['ticks'];cam=setup['cameras']
    codes=setup['id_map']
    assert list(codes)==list(IDS) and len(set(codes.values()))==len(codes)
    assert cam==[4,6] and len(frames)==len(cam)*len(ticks)
    assert len(frames.drop_duplicates(['camera','tick']))==len(frames)
    assert frames.frame_sha256.str.fullmatch('[0-9a-f]{64}').all()
    P=square(setup['board_mm']);K=np.array(setup['K'])
    assert np.array_equal(K,camera(2))
    for method in methods:
        observations=data[data.method==method]
        assert len(observations)==frames['count'].sum()
        lookup=defaultdict(list);service=defaultdict(float)
        for row in observations.itertuples(index=False):
            lookup[row.tick,row.camera,row.code].append(extract(row) if row.solved else None)
            service[row.tick,row.camera]+=row.ms
        def fetch(k,c,code):
            buf=lookup.get((k,c,code),[])
            return buf[0] if len(buf)==1 else None
        cost=frames.set_index(['tick','camera']).scan_ms.to_dict()
        for k in ticks:
            read=[cost[k,c] for c in cam]
            refine=[service[k,c] for c in cam]
            b=dict(method=method,tick=k,scan_ms=sum(read),refine_ms=sum(refine),solve_ms=0.,
                   parallel_ms=max(a+b for a,b in zip(read,refine)))
            b['unknown']=sum(len(v) for (tk,c,code),v in lookup.items() if tk==k and code not in codes.values())
            b['ambiguous']=sum(1 for (tk,c,code),v in lookup.items() if tk==k and len(v)>1)
            solutions=[]
            for d,code in codes.items():
                l,r=(fetch(k,c,code) for c in cam)
                opt=None
                if l is not None and r is not None:
                    t=time.perf_counter_ns();opt=stereo(P,K,l,r)
                    b['solve_ms']+=(time.perf_counter_ns()-t)*1.e-6
                solutions.append((d,l,r,opt))
            b['serial_ms']=b['scan_ms']+b['refine_ms']+b['solve_ms']
            b['parallel_ms']+=b['solve_ms']
            yield b,solutions
def score(setup,label,path,methods):
    frames=pd.read_csv(path/(label+'-exposures.csv'));data=pd.read_csv(path/(label+'-observed.csv'))
    all_fits=list(solve(data,frames,setup,methods))
    # Only here may an absent instrument, projected corners and room trajectory affect a score.
    ids=setup['cases'][label][0]
    q=pd.read_csv(path/(label+'-labels.csv'))
    refs={(u.tick,u.device_id,u.camera):extract(u) for u in q.itertuples(index=False)}
    g={d:truth(d,shift=setup['phase']) for d in IDS}
    times=[];events=[];audit=[]
    for b,results in all_fits:
        k=b['tick'];times.append(dict(case=label,**b))
        for d,l,r,opt in results:
            key=dict(case=label,tick=k,device_id=d,method=b['method'])
            e=dict(**key,present=d in ids,left=l is not None,right=r is not None,pose=opt is not None)
            events.append(e)
            if d not in ids:
                e['ghost']=l is not None or r is not None
                continue
            e['ghost']=False
            own=[];alien=[]
            for c,v in [(4,l),(6,r)]:
                if v is None:continue
                err={a:np.sqrt(np.mean(norm(refs[k,a,c]-v)**2)) for a in ids}
                own.append(err[d]);alien.append(min(err,key=err.get)!=d)
            e['closer_other']=any(alien)
            if own:e['corner_px']=max(own)
            if opt is None:continue
            rms,p,R=opt
            e.update(rms_px=rms,**{'p'+str(i):x for i,x in enumerate(p)},
                     **{'q'+str(i):x for i,x in enumerate(Rotation.from_matrix(R).as_quat())})
            y=(g[d]['p'][k],g[d]['r'][k])
            e.update(difference(y,p,R))
            wrong=IDS[1-IDS.index(d)]
            audit.append(dict(**key,rms_px=rms,
                shift_mm=difference(y,p+[.03,0,0],R)['centre_mm'],
                swap_mm=difference((g[wrong]['p'][k],g[wrong]['r'][k]),p,R)['centre_mm']))
    return events,times,audit
def joint(x):
    return x.pose&(x.centre_mm<=20)&(x.tip_mm<=20)&(x.wall_mm<=50)
def summary(events,times,audit):
    rows=[];load=[]
    for (label,method,device),x in events[events.present].groupby(['case','method','device_id']):
        c=audit[(audit.case==label)&(audit.method==method)&(audit.device_id==device)]
        p=x[x.pose]
        a=dict(case=label,method=method,device_id=device,n=len(x),left=x.left.sum(),right=x.right.sum(),pose=len(p),
          centre20=(p.centre_mm<=20).sum(),tip20=(p.tip_mm<=20).sum(),axis1=(p.axis_deg<=1).sum(),wall=p.wall_mm.count(),
          wall50=(p.wall_mm<=50).sum(),joint=joint(p).sum(),other=(x.closer_other==True).sum(),
          falsely_small=((p.rms_px<=.5)&~joint(p)).sum(),shift_bad=(c.shift_mm>20).sum(),swap_bad=(c.swap_mm>20).sum())
        for col in ['corner_px','rms_px','centre_mm','tip_mm','angle_deg','axis_deg','wall_mm']:
            for key,f in [('p50',.5),('p95',.95),('max',1.)]:a[col+'_'+key]=p[col].quantile(f)
        rows.append(a)
    for (label,method),x in times.groupby(['case','method']):
        r=dict(case=label,method=method,pairs=len(x),unknown=x.unknown.sum(),ambiguous=x.ambiguous.sum())
        for name in ('scan_ms','refine_ms','solve_ms','serial_ms','parallel_ms'):
            for key,f in [('p50',.5),('p95',.95),('p99',.99)]:r[name+'_'+key]=x[name].quantile(f)
        for name in ('serial_ms','parallel_ms'):
            age=[];queue=0.
            for value in x.sort_values('tick')[name]:
                queue=max(0.,queue-40.)+value;age.append(queue)
            r[name+'_fresh']=sum(u<=30 for u in age)
            r[name+'_replay']=sum(u<=120 for u in age)
            r[name+'_finish']=age[-1]
        load.append(r)
    return rows,load
def compare(e):
    out=[]
    for device in IDS:
        for method in sorted(e.method.unique()):
            x=e[(e.device_id==device)&(e.method==method)]
            a=x[x.case=='room'].set_index('tick');b=x[x.case=='solo'+device[-2:]].set_index('tick')
            if a.empty or b.empty:continue
            assert a.index.equals(b.index)
            out.append(dict(device_id=device,method=method,n=len(a),pair=a.pose.sum(),solo=b.pose.sum(),
                lost_pose=(b.pose&~a.pose).sum(),gain_pose=(a.pose&~b.pose).sum(),pair_good=joint(a).sum(),solo_good=joint(b).sum(),
                lost_good=(joint(b)&~joint(a)).sum(),gain_good=(joint(a)&~joint(b)).sum(),
                identical_pose=((a.pose&b.pose)&(a.p0==b.p0)&(a.p1==b.p1)&(a.p2==b.p2)&(a.q0==b.q0)&(a.q1==b.q1)&(a.q2==b.q2)&(a.q3==b.q3)).sum()))
    return out
def execute(origin,target):
    verify()
    src=source(origin);cfg=get(src/'setup.json')
    methods=cfg.get('methods',METHODS)
    events=[];timing=[];audit=[]
    for label in cfg['cases']:
        e,t,a=score(cfg,label,src,methods);events.extend(e);timing.extend(t);audit.extend(a)
    e,t,a=map(pd.DataFrame,[events,timing,audit])
    assert len(e)==2*len(t) and len(a)==e.pose.sum()-e.loc[~e.present,'pose'].sum()
    assert e.ghost.sum()==0
    rows,load=summary(e,t,a)
    paired=compare(e)
    out=start(target,'XS')
    for table,nm in [(e,'poses.csv.gz'),(t,'latency.csv'),(a,'negative.csv.gz'),(rows,'counts.csv'),(load,'cost.csv'),(paired,'paired.csv')]:
        write(out,table,nm)
    tab=pd.DataFrame(rows)
    print(tab.groupby(['case','method'])[['n','pose','centre20','tip20','wall50','joint','other','shift_bad','swap_bad']].sum().to_string())
    seal(out,dict(input_id=origin,input_sha256=sha(src/'manifest.json'),methods=methods,phase=cfg['phase'],
         definition='Left capture time. All requests in numerator counts, quantiles on emitted poses or finite rays. Right offset ignored by the solver.',
         service='Stereo pair in ms. Timings exclude generation, I/O, transfer, estimator and rendering. Parallel is max of two per-view totals plus serial stereo. FIFO sampled every 40 ms.'),
         ['independent_score.py','measure.py'])
if __name__=='__main__':execute(*sys.argv[1:])
