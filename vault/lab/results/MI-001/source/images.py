"""Two coded targets in the same mono image. Keep raw detections separate from scoring truth."""
from scan import *
import os,sys,re,time,json,datetime,shutil,subprocess,hashlib
from functools import lru_cache
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'paired'))
from common import sha,dump
from room import truth,IDS,norm,T,DT
SEED=184273
TAG={'OT-17':17,'OT-42':42}
FAM='APRILTAG_36h11'
AR='4X4_50'
DIST={4:-1,5:0,6:1}
SUP=6
def ready():
    v=subprocess.check_output(['git','-C',str(ROOT/'.runtime/markers/apriltag'),'rev-parse','HEAD'],text=True).strip()
    assert v=='94be783968e5091bcc9972c72c84fd63efce2935'
    return v
def models(family):
    yield 'cv-subpix',Open(family,True)
    yield 'cv-default',Open(family)
    if family==FAM:
        yield 'april-full',April(1)
        yield 'april-half',April(2)
        yield 'april-contrast',April(1,2,25)
def correspondence(mode,q):
    # Official 3.4.5 decoded order for an upright OpenCV bitmap is TR, TL, BL, BR.
    # AprilTag reports edge coordinates from the image boundary. Pixel centres start at 0 in OpenCV.
    return q[[1,0,3,2]]-.5 if mode.startswith('april') else q
def sanity():
    for fam in (FAM,AR):
        for key,scan in models(fam):
            for marker in TAG.values():
                mat=np.pad(bitmap(fam,marker,120),40,constant_values=255)
                centred=np.array([[39.5,39.5],[159.5,39.5],[159.5,159.5],[39.5,159.5]])
                for k in range(4):
                    row,=scan(np.ascontiguousarray(np.rot90(mat,k)))
                    assert row[0]==marker
                    err=norm(correspondence(key,row[1])-np.roll(centred,k,axis=0))
                    assert max(err)<.72,(fam,key,k,err)
            assert scan(np.full_like(mat,171))==[]
            print(fam,key,'identity and canonical corners: 8/8. Uniform field empty.')
            scan.close()
def optics(scale):
    w,h=1024*scale,576*scale
    return w,h,np.array([[900.*scale,0,(w-1)/2],[0,900.*scale,(h-1)/2],[0,0,1.]])
def quad(g,x,width,scale):
    _,_,K=optics(scale)
    points=np.array([[-1.,0,1],[1.,0,1],[1.,0,-1],[-1.,0,-1]])*(width/2000.)
    room=g['p'][:,None]+points@g['r'].transpose(0,2,1)
    c=room-[x,0,1.5]
    pix=c[:,:,[0,2,1]]*[1.,-1.,1.]@K.T
    return pix[:,:,:2]/pix[:,:,2:]
@lru_cache(maxsize=10)
def art(family,n):
    # Both dictionaries use the same 240 px black square and 48 px white border.
    return np.pad(np.where(bitmap(family,n)==255,235,18).astype('uint8'),48,constant_values=235)
def compose(depth,quad_at_t,family,a,blur,scale,x,k,seed,noise=True):
    # Opaque front-to-back ordering at each shutter sample, actual integrated exposure and detector noise.
    w,h,_=optics(scale)
    # Full sensor, no a priori crop is supplied to the detector.
    rng=np.random.default_rng(np.random.SeedSequence([seed,scale,x,k]))
    frame=np.full((h,w),171,np.uint8)
    # Partition the renderer into disjoint patches. The gray field is constant outside their support.
    u=np.array([[47.5,47.5],[287.5,47.5],[287.5,287.5],[47.5,287.5]],np.float32)
    traj={}
    boxes={}
    for d in IDS:
        main=quad_at_t[d][k]
        speed=(quad_at_t[d][k+1]-quad_at_t[d][k-1])/(2*DT)
        traj[d]=main[None]+speed[None]*(blur/1000.)*np.linspace(-.5,.5,7)[:,None,None]
        corners=traj[d].reshape(-1,2)
        extra=10+.3*np.ptp(corners,axis=0).max()
        boxes[d]=[np.floor(corners.min(0)-extra).astype(int),np.ceil(corners.max(0)+extra).astype(int)]
    left,right=IDS
    cross=np.all(np.maximum(boxes[left][0],boxes[right][0])<np.minimum(boxes[left][1],boxes[right][1]))
    groups=[IDS] if cross else [(d,) for d in IDS]
    for group in groups:
        lo=np.maximum(np.min([boxes[d][0] for d in group],axis=0),0)
        hi=np.minimum(np.max([boxes[d][1] for d in group],axis=0),(w,h))
        sw,sh=map(int,hi-lo)
        if min(sh,sw)<1:continue
        stack=np.zeros((sh,sw),np.float32)
        for j in range(7):
            patch=np.full((sh*SUP,sw*SUP),171,np.uint8)
            for d in sorted(group,key=lambda d:-depth[d][k]):
                target=((traj[d][j]-lo+.5)*SUP-.5).astype(np.float32)
                m=cv.getPerspectiveTransform(u,target)
                # Nearest texture on the supersampled lattice, then integrate area.
                cv.warpPerspective(art(family,a[d]),m,(sw*SUP,sh*SUP),dst=patch,flags=cv.INTER_NEAREST,borderMode=cv.BORDER_TRANSPARENT)
            stack+=cv.resize(patch,(sw,sh),interpolation=cv.INTER_AREA)
        box=cv.GaussianBlur(stack/7.,(5,5),.6)
        frame[lo[1]:hi[1],lo[0]:hi[0]]=np.clip(np.rint(box),0,255)
    if noise:
        # Fixed-pattern-free read noise. Two dictionaries use the same random field on each exposure.
        n=np.empty_like(frame,dtype=np.int16)
        cv.setRNGSeed(int(rng.integers(2**31-1)))
        cv.randn(n,0.,3.)
        cv.add(frame,n,frame,dtype=cv.CV_8U)
    return frame
def specs():
    for s,width,blur in [(1,60,1),(2,60,1),(4,60,1),(1,120,1),(2,60,8),(4,60,8)]:
        for family in (FAM,AR):
            yield s,width,blur,family
def empty(dest):
    # Same background and read-noise distribution. A separate exposure seed stream, no targets.
    results=[]
    for scale in (1,2,4):
        w,h,_=optics(scale)
        detectors=[(fam,key,detector) for fam in (FAM,AR) for key,detector in models(fam)]
        for i in range(20):
            seed=SEED+100*scale+i
            cv.setRNGSeed(seed)
            gray=np.empty((h,w),np.uint8)
            cv.randn(gray,171.,3.)
            for fam,key,det in detectors:
                hits=det(gray)
                results.append(dict(scale=scale,seed=seed,family=fam,method=key,count=len(hits),
                   registered=sum(int(k in TAG.values()) for k,*_ in hits),codes=' '.join(str(h[0]) for h in hits)))
        for _,_,d in detectors:d.close()
    pd.DataFrame(results).to_csv(dest/'empty.csv',index=False)
    print('Empty image calls',len(results),flush=True)
def execute(dest,probe=False):
    sanity();rev=ready()
    g={d:truth(d,shift=2) for d in IDS}
    depth={d:g[d]['p'][:,1] for d in IDS}
    src=dest/'source';src.mkdir()
    for f in [*Path(__file__).parent.glob('*.py'),*Path(__file__).parent.glob('*.c'),*Path(__file__).parent.glob('*.sh'),
              ROOT/'src/common.py',Path(__file__).parent.parent/'paired/room.py',Path(__file__).parent.parent/'paired/wire.py']:
        shutil.copy(f,src/f.name)
    (dest/'crops').mkdir()
    ticks=[22,42,102] if probe else list(range(2,T,4))
    cams=[4,5,6]
    dump(dest/'setup.json',dict(start=datetime.datetime.now(datetime.timezone.utc).isoformat(),cv=cv.__version__,april=rev,
        seed=SEED,simulated=True,side='Black border included, white quiet area adds 20% per side. Flat ideal plate at body centre.',
        scenarios=list(specs()),id_map=TAG,shift_ticks=2,cameras=cams,shots=ticks,
        image='Synchronized mono pinholes at (X,0,1.5) looking along +Y. Focal 900s px, 1024s by 576s. Centre of sensor. No lens distortion.',
        shutter='Seven inclusive uniform samples, constant instantaneous image velocity from the synthetic generator. Sixfold supersampling, 0.6 px blur, additive read noise SD 3 gray levels. Two ideal plates, no hands, no scenery.',
        deadline='Runtime per detector for diagnostics only. No acquisition, transfer or real-time guarantee. One CPU thread per call.'))
    start=time.monotonic()
    for number,(scale,width,blur,fam) in enumerate(specs()):
        label=f's{scale}-{width}-{blur}-{fam}'
        decoders=list(models(fam));events=[];found=[];reference=[]
        for x in cams:
            q={d:quad(g[d],x,width,scale) for d in IDS}
            for k in ticks:
                img=compose(depth,q,fam,TAG,blur,scale,x,k,SEED)
                fid=dict(camera=x,tick=k)
                for d in IDS:
                    target=q[d][k];gap=norm(np.roll(target,-1,axis=0)-target)
                    reference.append(dict(**fid,device_id=d,min_px=gap.min(),avg_px=gap.mean(),
                         **{'u'+str(i):v for i,v in enumerate(target.flat)}))
                if x==5 and k in (22,42,102,262):
                    centres=[q[d][k].mean(0) for d in IDS]
                    for d,p in zip(IDS,centres):
                        i,j=np.round(p).astype(int);l=64*scale
                        cut=img[max(0,j-l):j+l,max(0,i-l):i+l]
                        assert cv.imwrite(str(dest/'crops'/f'{label}-{k}-{d}.png'),cut)
                signature=hashlib.sha256(img).hexdigest()
                for mode,scan in decoders:
                    t0=time.perf_counter_ns();hits=scan(img);ms=(time.perf_counter_ns()-t0)*1e-6
                    events.append(dict(**fid,method=mode,count=len(hits),ms=ms,sha256=signature))
                    for code,corners,ham,margin in hits:
                        mapped=correspondence(mode,corners)
                        found.append(dict(**fid,method=mode,code=code,hamming=ham,margin=margin,
                                         **{'u'+str(i):v for i,v in enumerate(mapped.flat)}))
                assert hashlib.sha256(img).hexdigest()==signature
        for _,detector in decoders:detector.close()
        for suffix,data in [('detected',found),('frames',events),('reference',reference)]:
            pd.DataFrame(data).to_csv(dest/(label+'-'+suffix+'.csv'),index=False,float_format='%.12g')
        print(number+1,label,len(events),'reader calls',dict(pd.DataFrame(events).groupby('method')['count'].sum().astype(int).items()),
              round(time.monotonic()-start,1),flush=True)
    if not probe:empty(dest)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('MI-[A-Za-z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    execute(dest,'--probe' in sys.argv)
