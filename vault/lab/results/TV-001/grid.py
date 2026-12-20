"""Qualify the printed border before testing corner accuracy. See camera_grid.md."""
from scan import ROOT,ct,P,I,cv,np,April,codebook
from images import correspondence,FAM
from tum_fetch import RAW,files,check
import time,tarfile,zipfile,io,csv
from pathlib import Path
from collections import Counter
from photo import pattern,refine
from edge import edge
from common import norm
lib=ct.CDLL(str(ROOT/'.runtime/markers/grid.so'))
lib.grid_scanner.argtypes=[I];lib.grid_scanner.restype=P
class Grid(April):
    def __init__(self,width=2):
        self.ptr=lib.grid_scanner(width);assert self.ptr
def read_index(tar):
    index={}
    for obj in tar.getmembers():
        if obj.name.endswith('.png') and '/mav0/cam' in obj.name and '/data/' in obj.name:
            parts=obj.name.split('/')
            assert obj.isfile() and 0<obj.size<2_000_000 and parts[-3] in ('cam0','cam1')
            k=int(Path(obj.name).stem)
            tag=(k,int(parts[-3][-1]))
            assert tag not in index
            index[tag]=obj
    ticks=sorted(set(k for k,c in index))
    assert len(index)==len(ticks)*2
    return index,ticks
def raw(z,m):
    v=cv.imdecode(np.frombuffer(z.extractfile(m).read(),np.uint8),cv.IMREAD_UNCHANGED)
    assert v.dtype==np.uint16 and v.shape==(512,512)
    return v
def scale(v,s=65535):
    return np.clip(np.rint(v*(255./float(s))),0,255).astype(np.uint8)
def synthetic():
    for w in (1,2):
        a=Grid(w)
        for code in range(36):
            m=np.pad(cv.aruco.generateImageMarker(codebook(FAM),code,120,borderBits=w),32,constant_values=255)
            f=np.array([[31.5,31.5],[151.5,31.5],[151.5,151.5],[31.5,151.5]])
            for j in range(4):
                h,=a(np.ascontiguousarray(np.rot90(m,j)))
                assert h[0]==code and h[2]==0
                q=correspondence('april-full',h[1])
                assert max(norm(q-np.roll(f,j,axis=0)))<.72
        a.close()
    print('36 × four turns × two border widths passed')
def qualification():
    synthetic()
    grids=[Grid(1),Grid(2)]
    cvd=[]
    for width in [1,2]:
        p=cv.aruco.DetectorParameters();p.markerBorderBits=width
        cvd.append(cv.aruco.ArucoDetector(codebook(FAM),p))
    for f in files:
        if not f.endswith('.tar'):continue
        with tarfile.open(RAW/f,'r') as z:
            idx,ticks=read_index(z);print(f,len(ticks),'pairs')
            for k in ticks[::len(ticks)//5]:
                u=raw(z,idx[k,0])
                counts=[];xy={}
                for lum in [65535,np.percentile(u,95),np.percentile(u,90)]:
                    im=scale(u,lum)
                    hits=[a(im) for a in grids]
                    kp=[{h[0]:correspondence('april-full',h[1]) for h in v if h[0]<36} for v in hits]
                    qr=[]
                    for a in cvd:
                        corners,ids,_=a.detectMarkers(im)
                        qr.append({int(t):x.reshape(4,2) for t,x in zip(ids.ravel(),corners) if t<36} if ids is not None else {})
                    both=sorted(set(qr[1])&set(kp[1]))
                    err=np.median([norm(qr[1][p]-kp[1][p]).mean() for p in both]) if both else np.nan
                    counts.append([*map(len,kp),*map(len,qr),len(both),float(round(err,2))])
                    xy.update(kp[1])
                print(k,counts)
                if len(xy)>=28 and not hasattr(qualification,'shown'):
                    print({p:xy[p].round(1).tolist() for p in [0,1,6,35] if p in xy});qualification.shown=True
    for a in grids:a.close()
if __name__=='__main__':qualification()
