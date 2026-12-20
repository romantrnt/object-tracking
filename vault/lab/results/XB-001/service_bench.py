"""One stereo job, measured wall time. Two detector instances with independent scratch space."""
from independent import *
from independent_score import source,seal,start,write,get,stereo,extract,square,norm
from contrast import selective
from quick import rapid
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict,Counter
import platform,os
P=square(60)
def eye(img,d):
    entries=[];keys=defaultdict(list)
    seen,pixels,windows=selective(img,d)
    for tag,pts,_,_ in seen:
        if tag in TAG.values():
            q,c=rapid(img,correspondence('april-full',pts),tag)
        else:q,c=None,0
        entries.append((tag,q,c));keys[tag].append(q)
    return {k:v[0] for k,v in keys.items() if len(v)==1 and v[0] is not None},entries
def pair(img,det,pool):
    t=time.perf_counter_ns()
    if pool is None:
        a,b=[eye(x,y) for x,y in zip(img,det)]
    else:
        futures=[pool.submit(eye,x,y) for x,y in zip(img,det)]
        a,b=[f.result() for f in futures]
    xy=[]
    for device,tag in TAG.items():
        l,r=a[0].get(tag),b[0].get(tag)
        fit=stereo(P,K,l,r) if l is not None and r is not None else None
        xy.append((device,l is not None,r is not None,fit))
    latency=(time.perf_counter_ns()-t)*1.e-6
    return xy,(a[1],b[1]),latency
def run(scan,solve,name,probe):
    root=source(scan);prev=source(solve)
    setup=get(root/'setup.json')
    assert get(prev/'setup.json')['input_sha256']==sha(root/'manifest.json')
    assert setup['april']==ready() and setup['cv']==cv.__version__ and setup['id_map']==TAG
    assert setup['phase']==phase and setup['board_mm']==60
    ticks=setup['ticks'][::33] if probe else setup['ticks']
    ref=pd.read_csv(prev/'poses.csv.gz')
    ref=ref[ref.method=='photo'].set_index(['case','tick','device_id'])
    out=start(name,'XB')
    g={d:truth(d,shift=phase) for d in IDS}
    det=April(1),April(1)
    times=[];corners=[];poses=[];stamp=time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for label,spec in cases.items():
            frames=pd.read_csv(root/(label+'-exposures.csv')).set_index(['tick','camera'])
            old=pd.read_csv(root/(label+'-observed.csv'))
            seen=defaultdict(list)
            for r in old[old.method=='photo'].itertuples(index=False):seen[r.tick,r.camera].append(r)
            for i,k in enumerate(ticks):
                img=[render(g,c,k,spec) for c in (4,6)]
                for x,c in zip(img,(4,6)):assert hashlib.sha256(x).hexdigest()==frames.loc[(k,c),'frame_sha256']
                t=dict(case=label,method='photo',tick=k,first='parallel' if i%2 else 'serial')
                outputs={}
                for worker in ((pool,None) if i%2 else (None,pool)):
                    a,b,dt=pair(img,det,worker)
                    m='parallel' if worker else 'serial';t[m+'_ms']=dt
                    outputs[m]=[a,b]
                times.append(t)
                results,lenses=outputs['parallel'];z,l=outputs['serial']
                for c,aa,bb in zip((4,6),lenses,l):
                    f=seen[k,c]
                    assert Counter(x[0] for x in aa)==Counter(y[0] for y in bb)==Counter(row.code for row in f)
                    # Pair repeated codes by stable order for diagnostics only. The estimator rejects duplicates.
                    for (tag,p,it),(tag2,q,its),rr in zip(aa,bb,f):
                        assert tag==tag2==rr.code and it==its
                        assert (p is not None)==(q is not None)==bool(rr.solved)
                        err=np.nan
                        if p is not None:
                            assert np.array_equal(p,q)
                            err=max(norm(p-extract(rr)))
                        corners.append(dict(case=label,tick=k,camera=c,tag=tag,solved=p is not None,steps=it,delta_px=err))
                for (d,a,b,x),(e,f,h,y) in zip(results,z):
                    r=ref.loc[label,k,d]
                    assert d==e and a==f==r.left and b==h==r.right
                    assert (x is not None)==(y is not None)==bool(r.pose)
                    v=dict(case=label,tick=k,method='photo',device_id=d,pose=x is not None)
                    if x is not None:
                        assert all(np.array_equal(u,w) for u,w in zip(x,y))
                        rms,p,R=x
                        Q=Rotation.from_matrix(R).as_quat()
                        dp=1000*norm(p-r[['p0','p1','p2']].to_numpy(float))
                        dq=Rotation.from_quat(r[['q0','q1','q2','q3']].to_numpy(float)).as_matrix().T@R
                        v.update(rms_px=rms,delta_mm=dp,delta_angle_deg=np.degrees(Rotation.from_matrix(dq).magnitude()),
                          **{'p'+str(j):u for j,u in enumerate(p)},**{'q'+str(j):u for j,u in enumerate(Q)})
                    poses.append(v)
            frame=pd.DataFrame(times);frame=frame[frame.case==label]
            print(label,len(frame),frame[['serial_ms','parallel_ms']].quantile([.5,.95,.99]).to_numpy().round(3).tolist(),
                'within 8 ms',(frame[['serial_ms','parallel_ms']]<=8).sum().tolist(),round(time.monotonic()-stamp,1),flush=True)
    for d in det:d.close()
    geom=pd.DataFrame(poses)
    check=pd.DataFrame(corners)
    d=check.delta_px.max(),geom.delta_mm.max(),geom.delta_angle_deg.max()
    print('Max change px, mm, deg',d,'fallback',(check.steps<0).sum(),'total',len(check))
    assert d[0]<1.e-6 and d[1]<1.e-4 and d[2]<1.e-4
    write(out,poses,'poses.csv.gz');write(out,corners,'comparisons.csv');write(out,times,'latency.csv')
    agg=[]
    for label,t in pd.DataFrame(times).groupby('case',sort=False):
        for m in ['serial','parallel']:
            x=t[m+'_ms']
            agg.append(dict(case=label,method=m,n=len(x),**{'ms_p'+str(q):x.quantile(q/100) for q in (50,95,99,100)},
                         by8=(x<=8).sum(),by18=(x<=18).sum(),by38=(x<=38).sum()))
    write(out,agg,'cost.csv')
    seal(out,dict(inputs={k:sha(source(k)/'manifest.json') for k in [scan,solve]},phase=phase,probe=probe,cv=cv.__version__,
        cpu=platform.machine(),logical_processors=os.cpu_count(),workers=2,python=platform.python_version(),
        order='Serial first on even pair index, alternating. Detector for each lens. OpenCV internal parallelism off. All data preloaded per exposure, no dropped timer samples.',
        measured='Monotonic host timer before dispatch to after stereo pose solutions. Serial = single caller. Parallel = one task per eye and both pose solves in caller. Same frames, warm cache effects possible. Excludes image synthesis, checksum, audits, transfer, filter, display.'),
         ['service_bench.py','quick.py','quick.sh','quick.c','blur.c','contrast.py','concurrent.md','measure.py'])
if __name__=='__main__':run(*sys.argv[1:4],'--probe' in sys.argv)
