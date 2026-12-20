"""Profile a contrast proposal front end. Repeat against all original pixels including the empty space."""
from independent import *
from independent_score import source,start,seal,write,extract,get
from common import norm
from compiled import update,check
from contrast import selective
from collections import defaultdict,Counter
def controls(det):
    blank=np.full((H,W),171,dtype='u1')
    cv.setRNGSeed(81641)
    for dense in (False,True):
        if dense:
            x=np.empty_like(blank);cv.randu(x,0,255)
            from contrast import windows
            assert windows(x)==[(0,0,W,H)]
        else:
            assert selective(blank,det)[0]==[]
    tests=[]
    for dic in [[17],[42],[17,42],[17,17,42],[17,42,42],[17,19,42],[33]]:
        frame=blank.copy()
        for j,code in enumerate(dic):
            img=cv.resize(art(FAM,code),(84,84),interpolation=cv.INTER_AREA)
            i=12+160*j
            frame[150:234,i:i+84]=img
        seen=Counter(d[0] for d in selective(frame,det)[0])
        assert seen==Counter(dic)
        routed=sorted(d for d in seen if seen[d]==1 and d in TAG.values())
        assert routed==sorted(d for d in dic if dic.count(d)==1 and d in TAG.values())
        tests.append(dict(printed=dic,unique_registered=routed))
    return tests
def run(key,dest,probe=False):
    base=source(key)
    s=get(base/'setup.json')
    assert s['april']==ready() and s['cv']==cv.__version__ and s['phase']==phase
    ticks=s['ticks'][::33] if probe else s['ticks']
    d=April(1);tested=controls(d)
    g={z:truth(z,shift=phase) for z in IDS}
    out=start(dest,'XR');s.update(input_id=key,input_sha=sha(base/'manifest.json'),probe=probe,ticks=ticks,controls=tested,methods=['native','photo'])
    summary=[];audit=[];elapsed=time.monotonic()
    for label,spec in cases.items():
        meta=pd.read_csv(base/(label+'-exposures.csv')).set_index(['tick','camera'])
        full=pd.read_csv(base/(label+'-observed.csv'))
        previous=defaultdict(list)
        for row in full[full.method=='native'].itertuples(index=False):previous[row.tick,row.camera].append(row)
        rows=[];frames=[]
        for k in ticks:
            for c in (4,6):
                img=render(g,c,k,spec)
                digest=hashlib.sha256(img).hexdigest()
                assert digest==meta.loc[(k,c),'frame_sha256']
                # The timer excludes regeneration, checksum and audit lookups.
                t=time.perf_counter_ns()
                hits,pixels,n=selective(img,d)
                delay=(time.perf_counter_ns()-t)*1.e-6
                frames.append(dict(tick=k,camera=c,count=len(hits),frame_sha256=digest,scan_ms=delay,area=pixels/img.size,regions=n))
                raw=previous[k,c]
                for code,p,dist,margin in hits:
                    q=None
                    for method in ('native','photo'):
                        t=time.perf_counter_ns()
                        if code in TAG.values():
                            q=correspondence('april-full',p)
                            if method=='photo':q=update(img,q,code)
                        cost=(time.perf_counter_ns()-t)*1.e-6
                        rec=dict(tick=k,camera=c,code=code,distance=dist,margin=margin,method=method,ms=cost,solved=q is not None)
                        if q is not None:rec.update({'u'+str(j):v for j,v in enumerate(q.ravel())})
                        rows.append(rec)
                a=Counter(r.code for r in raw);b=Counter(r[0] for r in hits)
                for code in set(TAG.values())|set(a)|set(b):
                    delta=np.nan
                    if code in TAG.values() and a[code]==1 and b[code]==1:
                        q=correspondence('april-full',next(v[1] for v in hits if v[0]==code))
                        actual=extract(next(v for v in raw if v.code==code))
                        delta=max(norm(q-actual))
                    audit.append(dict(case=label,tick=k,camera=c,code=code,in_register=code in TAG.values(),
                                     full=a[code],regions=b[code],corner_change_px=delta))
        refs=pd.read_csv(base/(label+'-labels.csv'))
        write(out,rows,label+'-observed.csv');write(out,frames,label+'-exposures.csv');write(out,refs[refs.tick.isin(ticks)],label+'-labels.csv')
        f=pd.DataFrame(frames);h=pd.DataFrame(audit);h=h[h.case==label]
        registered=h[h.in_register]
        a=dict(case=label,n=len(f),area=f.area.mean(),windows=f.regions.mean(),p50_scan=f.scan_ms.median(),p95_scan=f.scan_ms.quantile(.95),
          lost=((registered.full==1)&(registered.regions!=1)).sum(),new=((registered.full!=1)&(registered.regions==1)).sum(),
          foreign_full=h[~h.in_register].full.sum(),foreign_select=h[~h.in_register].regions.sum(),max_delta=registered.corner_change_px.max())
        summary.append(a)
        print(label,'lost',a['lost'],'new',a['new'],'p50/95 ms',round(a['p50_scan'],3),round(a['p95_scan'],3),'time',round(time.monotonic()-elapsed,1),flush=True)
    d.close()
    write(out,audit,'audit.csv');write(out,summary,'summary.csv')
    seal(out,s,['windowed.py','service.md','contrast.py','compiled.py','blur.c','blur.sh','photo.py','independent.py'])
if __name__=='__main__':run(*sys.argv[1:3],'--probe' in sys.argv)
