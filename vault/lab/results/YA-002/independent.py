"""A second synthetic optical chain. Inverse projective sampling of moving opaque plates."""
from images import April,art,cv,sha,ROOT,truth,IDS,DT,FAM,TAG,correspondence,ready,optics,datetime,np,pd,sys,time,shutil,Path,re,dump
from photo import refine,pattern,SQ
from edge import edge
from scipy.spatial.transform import Rotation
import hashlib
SEED=72691
phase=17
cases={'plain':(IDS,.60,1.,0.,False,False),'room':(IDS,.60,1.,0.,True,False),
       'soft':(IDS,1.10,1.,0.,True,False),'jpeg':(IDS,.60,1.,0.,True,True),
       'drag':(IDS,.60,8.,0.,True,False),'late':(IDS,.60,1.,3.,True,False),
       'solo17':(IDS[:1],.60,1.,0.,True,False),'solo42':(IDS[1:],.60,1.,0.,True,False)}
W,H,K=optics(2)
def pose(g,k,offset_ms):
    i=k-1 if offset_ms<0 else k
    u=offset_ms/1000+(k-i)*DT
    v=g['v'][i];a=(g['v'][i+1]-v)/DT
    return g['p'][i]+u*(v+.5*u*a),g['r'][i]@Rotation.from_rotvec(g['omega'][i]*u).as_matrix()
def projection(g,k,c,offset_ms):
    p,r=pose(g,k,offset_ms)
    obj=np.c_[SQ[:,0],np.zeros(4),-SQ[:,1]]*.03
    xyz=p+obj@r.T-[c,0,1.5]
    pix=xyz[:,[0,2,1]]*[1,-1,1]@K.T
    return pix[:,:2]/pix[:,2:],p[1]
def tile(g,c,k,ids,exp,delta):
    times=delta+exp*((np.arange(5)+.5)/5-.5)
    M={d:pattern(FAM,TAG[d]) for d in ids}
    frames=[{d:projection(g[d],k,c,t) for d in ids} for t in times]
    # Separate patches avoid a large bounding rectangle between the two hands.
    boxes=[]
    for d in ids:
        points=np.vstack([f[d][0] for f in frames])
        boxes.append((np.floor(points.min(0)-15).astype(int),np.ceil(points.max(0)+16).astype(int),[d]))
    if len(boxes)>1 and np.all(np.maximum(boxes[0][0],boxes[1][0])<np.minimum(boxes[0][1],boxes[1][1])):
        boxes=[(np.minimum(boxes[0][0],boxes[1][0]),np.maximum(boxes[0][1],boxes[1][1]),ids)]
    for lo,hi,active in boxes:
        lo=np.maximum(lo,0);hi=np.minimum(hi,[W,H])
        w,h=hi-lo
        if min(w,h)<=0:continue
        yy,xx=np.indices((4*h,4*w),dtype='f4')
        lattice=np.dstack((lo[0]-.5+(xx+.5)*.25,lo[1]-.5+(yy+.5)*.25)).astype('f4').reshape(-1,1,2)
        result=np.zeros((h,w),dtype='f4')
        for frame in frames:
            pixels=np.full(len(lattice),171.,dtype='f4')
            for d in sorted(active,key=lambda d:-frame[d][1]):
                Hinv=cv.getPerspectiveTransform(frame[d][0].astype('f4'),SQ.astype('f4'))
                uv=cv.perspectiveTransform(lattice,Hinv).reshape(-1,2)
                s=np.amax(np.abs(uv),axis=1)
                pixels[s<1.4]=235
                hit=s<1
                ix=np.minimum(7,np.floor((uv[hit]+1.)*4).astype(int))
                pixels[hit]=235.-217.*M[d][ix[:,1],ix[:,0]]
            result+=cv.resize(pixels.reshape(4*h,4*w),(w,h),interpolation=cv.INTER_AREA)/len(frames)
        yield lo,hi,result
def render(g,c,k,spec,seed=SEED,noise=6.):
    ids,blur,exp,lag,room,jpeg=spec
    cut=lag if c==6 else 0.
    # Room illuminance is an image-plane gain field. It represents a sensitivity test.
    x=np.arange(W,dtype='f4')
    gain=(.72+.24*np.cos(x*.006+k*.009)+.11*np.sin(.086*x+c)) if room else np.ones_like(x)
    gain=np.clip(gain,.32,1.)
    y0=np.rint(255*(171*cv.GaussianBlur(gain[None,:],(9,1),blur,borderType=cv.BORDER_REFLECT_101)[0]/255.)**.82).astype(np.uint8) if room else np.full(W,171,np.uint8)
    img=np.tile(y0,(H,1))
    for lo,hi,patch in tile(g,c,k,ids,exp,cut):
        xs=slice(lo[0],hi[0]);ys=slice(lo[1],hi[1])
        t=patch*gain[None,xs]
        val=cv.GaussianBlur(t,(9,9),blur,borderType=cv.BORDER_REFLECT_101)
        if room:val=255.*np.maximum(val/255.,0.)**.82
        img[lo[1]+4:hi[1]-4,lo[0]+4:hi[0]-4]=np.clip(np.rint(val[4:-4,4:-4]),0,255)
    n=np.empty_like(img,dtype=np.int16)
    cv.setRNGSeed(seed+c*10000+k)
    cv.randn(n,0.,noise if room else 3.)
    cv.add(img,n,img,dtype=cv.CV_8U)
    if jpeg:
        ok,buf=cv.imencode('.jpg',img,[cv.IMWRITE_JPEG_QUALITY,60])
        assert ok
        img=cv.imdecode(buf,cv.IMREAD_GRAYSCALE)
    return img
def refine_one(img,row,method):
    raw=correspondence('april-full',row[1])
    center=np.rint(raw.mean(0)).astype(int)
    lo=np.maximum(center-36,0);hi=np.minimum(center+36,[W,H])
    small=img[lo[1]:hi[1],lo[0]:hi[0]]
    if method=='native':return raw
    if method=='edge':return edge(small,lo,raw)
    if method=='photo':
        r=refine(small,lo,raw,pattern(FAM,row[0]))
        if r is not None:return r[0]
    return None
def execute(name,probe,restore=False):
    assert __debug__ and re.fullmatch('XI-[A-Za-z0-9-]+',name)
    src=Path(__file__).resolve().parent
    rev=ready();detector=April(1)
    g={d:truth(d,shift=phase) for d in IDS}
    out=ROOT/'runs'/name;out.mkdir(parents=True,exist_ok=False)
    (out/'source').mkdir();(out/'samples').mkdir()
    for k in ['independent.py','photo.py','edge.py','TAS-LICENSE','scan.py','scanner.c','images.py','challenge.md']:
        shutil.copyfile(src/k,out/'source'/k)
    ticks=[2,38,278,650] if probe else list(range(2,800,4))
    dump(out/'setup.json',dict(seed=SEED,april=rev,cv=cv.__version__,family=FAM,phase=phase,simulated=True,
         id_map=TAG,cases=cases,fields='IDs, PSF sigma pixels, exposure ms, right lag ms, tone/gain/read noise, JPEG 60',
         cameras=[4,6],K=K,board_mm=60,ticks=ticks,start=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    start=time.monotonic()
    for nm,spec in cases.items():
        if restore and nm not in ('solo17','solo42'):
            from common import get
            prior=ROOT/'runs/XI-001'
            assert not probe and sha(prior/'source/independent.py')=='ce43cc3375db5795b03e670aed5d56110ba0eb6eab19787a3c9b97d1d5b981ff'
            for f in (prior/'source').iterdir():
                assert f.name=='independent.py' or sha(f)==sha(out/'source'/f.name)
            before=get(prior/'setup.json');now=get(out/'setup.json')
            assert {k:v for k,v in before.items() if k!='start'}=={k:v for k,v in now.items() if k!='start'}
            exp,obs,labs=[pd.read_csv(prior/(nm+'-'+what+'.csv')) for what in ('exposures','observed','labels')]
            pairs={(k,c) for k in ticks for c in (4,6)}
            assert len(exp)==len(pairs)==400 and set(zip(exp.tick,exp.camera))==pairs
            assert exp.frame_sha256.str.fullmatch(r'[a-f0-9]{64}').all()
            assert len(labs)==800 and set(zip(labs.tick,labs.camera,labs.device_id))=={(k,c,d) for k,c in pairs for d in IDS}
            assert len(obs)==3*exp['count'].sum()
            assert (obs.groupby('method').size()==exp['count'].sum()).all()
            for r in exp.itertuples(index=False):
                assert hashlib.sha256(render(g,r.camera,r.tick,spec)).hexdigest()==r.frame_sha256
            samples=list((prior/'samples').glob(nm+'-*'))
            assert len(samples)==12
            for f in list(prior.glob(nm+'-*.csv'))+samples:
                p=out/f.relative_to(prior);shutil.copyfile(f,p);assert sha(p)==sha(f)
            print('Preserved',nm,len(exp),'verified frames and',len(obs),'detector rows',flush=True)
            continue
        rows=[];events=[];refs=[]
        for k in ticks:
            for c in (4,6):
                img=render(g,c,k,spec)
                checksum=hashlib.sha256(img).hexdigest()
                t=time.perf_counter_ns();hits=detector(img)
                wall=(time.perf_counter_ns()-t)*1e-6
                events.append(dict(tick=k,camera=c,count=len(hits),frame_sha256=checksum,scan_ms=wall))
                for row in hits:
                    for method in ['native','edge','photo']:
                        t=time.perf_counter_ns()
                        result=refine_one(img,row,method) if row[0] in TAG.values() else None
                        wall=(time.perf_counter_ns()-t)*1e-6
                        r=dict(tick=k,camera=c,code=row[0],distance=row[2],margin=row[3],method=method,ms=wall,solved=result is not None)
                        if result is not None:r.update({'u'+str(i):v for i,v in enumerate(result.ravel())})
                        rows.append(r)
                for d in spec[0]:
                    q,z=projection(g[d],k,c,spec[3] if c==6 else 0.)
                    refs.append(dict(tick=k,camera=c,device_id=d,**{'u'+str(i):v for i,v in enumerate(q.ravel())}))
                    if k in (38,278,650):
                        x,y=np.rint(q.mean(0)).astype(int)
                        assert cv.imwrite(str(out/'samples'/f'{nm}-{c}-{k}-{TAG[d]}.png'),img[y-52:y+52,x-52:x+52])
        for label,table in [('observed',rows),('exposures',events),('labels',refs)]:
            pd.DataFrame(table).to_csv(out/(nm+'-'+label+'.csv'),index=False,float_format='%.14g')
        print(nm,len(events),'images',sum(e['count'] for e in events),'decoded',
              pd.DataFrame(rows).groupby('method').solved.sum().to_dict(),'elapsed',round(time.monotonic()-start,2),flush=True)
    detector.close()
    if restore:dump(out/'recovery.json',dict(from_run='XI-001',initial_start=before['start'],verified=2400,restored=list(cases)[:6],recomputed=['solo17','solo42']))
    dump(out/'manifest.json',{str(f.relative_to(out)):sha(f) for f in sorted(out.rglob('*')) if f.is_file()})
    print('Sealed',name,sha(out/'manifest.json'))
if __name__=='__main__':execute(sys.argv[1],'--probe' in sys.argv,'--restore-pair' in sys.argv)
