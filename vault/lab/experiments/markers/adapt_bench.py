"""Joint optical width. Compare equivalent stereo requests with real two-worker wall times."""
from service_bench import *
from independent_score import difference
from focus import adapting,veto
methods=('photo','locked','iso','axes')
def eye_scan(img,d,method):
    entries=[];seen=defaultdict(list)
    detections,_,_=selective(img,d)
    for tag,pts,dist,margin in detections:
        q=None;record=(0,None)
        if tag in TAG.values():
            guess=correspondence('april-full',pts)
            if method=='photo':
                q,it=rapid(img,guess,tag);record=it,None
            else:q,record=adapting(img,guess,tag,methods.index(method)-1)
        flag=veto(record) if method!='photo' else q is None
        rows=(tag,dist,margin,q,flag,record)
        seen[tag].append(rows);entries.append(rows)
    return {k:v[0] for k,v in seen.items() if len(v)==1 and v[0][3] is not None},entries
def measure(img,det,pool,method):
    t=time.perf_counter_ns()
    futures=[pool.submit(eye_scan,x,y,method) for x,y in zip(img,det)]
    a,b=[f.result() for f in futures]
    xy=[]
    for device,tag in TAG.items():
        l,r=a[0].get(tag),b[0].get(tag)
        fit=stereo(P,K,l[3],r[3]) if l and r else None
        reject=bool(not l or not r or l[4] or r[4])
        xy.append((device,l is not None,r is not None,fit,reject))
    latency=(time.perf_counter_ns()-t)*1.e-6
    return xy,(a[1],b[1]),latency
def run(scan,checked,name,probe,hold):
    root=source(scan);prev=source(checked);setup=get(root/'setup.json')
    assert get(prev/'setup.json')['inputs'][scan]==sha(root/'manifest.json')
    assert setup['april']==ready() and setup['cv']==cv.__version__ and setup['id_map']==TAG
    assert setup['phase']==phase and setup['board_mm']==60
    ticks=setup['ticks'][::33] if probe else setup['ticks']
    ref=pd.read_csv(prev/'poses.csv.gz').set_index(['case','tick','device_id'])
    setting=cases
    shift=phase;seed=SEED;noise=6.
    if hold:
        shift=61;seed=928637;noise=9.
        setting={k:(spec[0],.88,2.5,0.,True,False) for k,spec in cases.items() if k in ('room','solo17','solo42')}
    out=start(name,'YA')
    g={d:truth(d,shift=shift) for d in IDS}
    det=April(1),April(1)
    times=[];corners=[];poses=[];images=[];stamp=time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for label,spec in setting.items():
            frames=pd.read_csv(root/(label+'-exposures.csv')).set_index(['tick','camera'])
            for i,k in enumerate(ticks):
                img=[render(g,c,k,spec,seed,noise) for c in (4,6)]
                for x,c in zip(img,(4,6)):
                    h=hashlib.sha256(x).hexdigest()
                    if not hold:assert h==frames.loc[(k,c),'frame_sha256']
                    images.append(dict(case=label,tick=k,camera=c,sha256=h))
                order=methods[i%4:]+methods[:i%4]
                if i%8>=4:order=order[::-1]
                base=None
                for pos,method in enumerate(order):
                    results,lenses,ms=measure(img,det,pool,method)
                    idx=dict(tick=k,case=label,method=method)
                    times.append(dict(**idx,parallel_ms=ms,order=pos))
                    found=tuple(tuple(sorted(t[0] for t in u)) for u in lenses)
                    if base is not None:assert found==base
                    else:base=found
                    for c,rows in zip((4,6),lenses):
                        for tag,dist,margin,q,flag,(steps,m) in rows:
                            r=dict(**idx,tag=tag,camera=c,margin=margin,hamming=dist,solved=q is not None,reject=flag,steps=steps)
                            if m is not None:r.update(sx=m[0],sy=m[1],rms_gray=m[2],contrast=-m[3])
                            if q is not None:r.update({'u'+str(j):float(z) for j,z in enumerate(q.flat)})
                            corners.append(r)
                    for d,l,r,fit,reject in results:
                        present=d in spec[0]
                        v=dict(**idx,device_id=d,present=present,left=l,right=r,pose=fit is not None,reject=reject)
                        assert present or (not l and not r)
                        if not hold and method=='photo':
                            control=ref.loc[label,k,d];assert (fit is not None)==control.pose
                            if fit is not None:assert norm(fit[1]-control[['p0','p1','p2']].to_numpy(float))<1.e-8
                        if fit is not None:
                            rms,p,R=fit
                            Q=Rotation.from_matrix(R).as_quat()
                            v.update(rms_px=rms,**{'p'+str(j):u for j,u in enumerate(p)},**{'q'+str(j):u for j,u in enumerate(Q)})
                            v.update(difference((g[d]['p'][k],g[d]['r'][k]),p,R))
                        poses.append(v)
            print(label,len(images),len(poses),'elapsed',round(time.monotonic()-stamp,1),flush=True)
    for d in det:d.close()
    v=pd.DataFrame(poses);u=pd.DataFrame(corners);t=pd.DataFrame(times)
    groups=[];speed=[]
    for (label,method,d),part in v[v.present].groupby(['case','method','device_id'],sort=False):
        for gate in (False,True):
            a=part[part.pose&(~part.reject if gate else True)]
            good=(a.centre_mm<=20)&(a.tip_mm<=20)&(a.wall_mm<=50)
            groups.append(dict(case=label,method=method,device_id=d,gate=gate,n=len(part),solved=len(a),
                    joint=good.sum(),wrong=len(a)-good.sum(),wall_mm_p50=a.wall_mm.median(),wall_mm_p95=a.wall_mm.quantile(.95),
                    angle_deg_p95=a.angle_deg.quantile(.95),tip_mm_p95=a.tip_mm.quantile(.95)))
    for (label,method),p in t.groupby(['case','method'],sort=False):
        z=u[(u.case==label)&(u.method==method)&u.solved]
        speed.append(dict(case=label,method=method,n=len(p),
                     **{'ms_p'+str(k):p.parallel_ms.quantile(k/100) for k in [50,95,99,100]},by8=(p.parallel_ms<=8).sum(),
                     sx=z.sx.median(),sy=z.sy.median(),rms_gray=z.rms_gray.median()))
    write(out,v,'poses.csv.gz');write(out,u,'corners.csv.gz');write(out,t,'latency.csv')
    write(out,groups,'counts.csv');write(out,speed,'cost.csv');write(out,images,'images.csv')
    print(pd.DataFrame(groups).query('not gate').groupby(['case','method']).joint.sum().unstack().to_string())
    seal(out,dict(inputs={k:sha(source(k)/'manifest.json') for k in [scan,checked]},phase=shift,probe=probe,cv=cv.__version__,
        workers=2,python=platform.python_version(),holdout=hold,seed=seed,noise_sd=noise,conditions=setting,
        order='Latin rotation on camera pair index, reverse every fourth pair for four pairs. Both eyes have independent decoder contexts. Timer from dispatch to pose, excludes synthesis, IO and scoring.',
        rules='photo: fixed 0.68. locked: fixed 0.68 plus full tangent derivative. iso: estimate one width. axes: estimate two. Reject duplicate or unknown IDs, optional veto at a width limit or >24 gray RMS. Never use labels in selection.'),
         ['adapt_bench.py','width.md','focus.py','focus_controls.py','focus.sh','focus.c','quick.c','blur.c','contrast.py','independent.py','measure.py','service_bench.py'])
if __name__=='__main__':run(*sys.argv[1:4],'--probe' in sys.argv,'--holdout' in sys.argv)
