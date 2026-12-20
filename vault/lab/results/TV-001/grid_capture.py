"""Read every TUM VI calibration image. Detector-only pass. No grid coordinates are supplied."""
from grid import *
from level import prepare
from grid_wheel import grid_class,DIGEST
from tum_fetch import ATTRIBUTION
from independent_score import start,seal,write
from images import ready
from common import dump,get,sha
import sys,hashlib,pandas as pd
def readers():
    cvp=cv.aruco.DetectorParameters();cvp.markerBorderBits=2
    det=cv.aruco.ArucoDetector(codebook(FAM),cvp)
    def opencv(img):
        q,ID,_=det.detectMarkers(img)
        return [(int(i),x.reshape(4,2).astype('float64'),None,None) for i,x in zip(ID.ravel(),q)] if ID is not None else []
    one=Grid(1);two=Grid(2)
    def native(grid,img):
        return [(k,correspondence('april-full',q),ham,margin) for k,q,ham,margin in grid(img)]
    ag=grid_class()('t36h11')
    def external(img):
        # Same ordering as AprilTag 3, but OpenCV pixel origins.
        return [(int(h.tag_id),h.corners.reshape(4,2)[[1,0,3,2]].astype('float64'),None,None) for h in ag.detect(img)]
    engines=dict(thin=(lambda x:native(one,x),'raw'),full=(lambda x:native(two,x),'raw'),
                 gain=(lambda x:native(two,x),'p90'),cv=(opencv,'raw'),grid=(external,'raw'))
    return engines,(one,two)
def control(engines):
    # The isolated tag is a winding check. The grid-specific reader can report an expanded footprint.
    report=[]
    for i in range(36):
        m=np.pad(cv.aruco.generateImageMarker(codebook(FAM),i,120,borderBits=2),32,constant_values=255)
        f=np.array([[31.5,31.5],[151.5,31.5],[151.5,151.5],[31.5,151.5]])
        for j in range(4):
            img=np.ascontiguousarray(np.rot90(m,j))
            for name,(engine,_) in engines.items():
                h=engine(img);r=dict(reader=name,code=i,turn=j,found=len(h))
                if len(h)==1:
                    k,q,_,_=h[0]
                    err=np.array([norm(q-np.roll(f,u,axis=0)).mean() for u in range(4)])
                    r.update(match=k==i,winding=err.argmin()==j,mean_corner_px=err[j])
                    if name!='thin':assert k==i and err.argmin()==j,(name,i,j,h)
                report.append(r)
    return pd.DataFrame(report)
def run(key,probe=False):
    hashes={k:check(RAW/k,k) for k in files}
    engines,handles=readers()
    controls=control(engines)
    print(controls.groupby('reader')[['found','match','winding','mean_corner_px']].agg({'found':'sum','match':'count','winding':'count','mean_corner_px':'median'}).to_string())
    out=start(key,'TV');write(out,controls,'winding.csv')
    start_time=time.monotonic()
    for s in ('cam3','imu4'):
        frames=[];obs=[]
        with tarfile.open(RAW/('dataset-calib-'+s+'_512_16.tar'),'r') as z:
            index,ticks=read_index(z)
            for i,k in enumerate(ticks):
                if probe and i%95:continue
                for c in [0,1]:
                    u=raw(z,index[k,c])
                    mono=prepare(u,'raw');v=prepare(u,'p90')
                    h=hashlib.sha256(u).hexdigest()
                    for name,(eng,mode) in engines.items():
                        key=dict(frame=i,stamp_ns=k,camera=c,reader=name)
                        t=time.perf_counter_ns()
                        hits=eng(mono if mode=='raw' else v)
                        elapsed=(time.perf_counter_ns()-t)*1e-6
                        counts=Counter(item[0] for item in hits)
                        frames.append(dict(**key,sha256=h,found=len(hits),unique=sum(n==1 and 0<=p<36 for p,n in counts.items()),ms=elapsed))
                        for n,(code,q,ham,margin) in enumerate(hits):
                            obs.append(dict(**key,order=n,code=code,registered=0<=code<36 and counts[code]==1,hamming=ham,margin=margin,
                                **{'u'+str(j):x for j,x in enumerate(q.ravel())}))
                if i%100==0:print(s,i,'/',len(ticks),round(time.monotonic()-start_time,1),flush=True)
        frames=pd.DataFrame(frames);obs=pd.DataFrame(obs)
        assert frames.found.sum()==len(obs)
        print(s,frames.groupby('reader')[['unique','found']].sum().to_string())
        write(out,frames,s+'-frames.csv.gz');write(out,obs,s+'-corners.csv.gz')
    for a in handles:a.close()
    seal(out,dict(attribution=ATTRIBUTION,source='https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset',files=hashes,april=ready(),
         grid_wheel=DIGEST,opencv=cv.__version__,probe=probe,readers={k:v[1] for k,v in engines.items()},
         processing='16-bit stereo to mono8. Diagnostic one-cell border and four 2-cell readers. Full-frame proposals, canonical corner order. Per-call cost excludes common conversion.'),
         ['grid_capture.py','grid.py','grid.c','grid.sh','grid_wheel.py','tum_fetch.py','camera_grid.md','level.py'])
if __name__=='__main__':run(sys.argv[1],'--probe' in sys.argv)
