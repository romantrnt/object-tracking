from grid import *
from level import prepare
def trial(d='cam3'):
    spec=['raw','p90']
    a=Grid()
    readers={'full':a}
    for short,flag in [('opencv',cv.aruco.CORNER_REFINE_NONE),('cv-april',cv.aruco.CORNER_REFINE_APRILTAG),('cv-contour',cv.aruco.CORNER_REFINE_CONTOUR)]:
        opt=cv.aruco.DetectorParameters()
        opt.markerBorderBits=2;opt.cornerRefinementMethod=flag
        det=cv.aruco.ArucoDetector(codebook(FAM),opt)
        def scan(img,det=det):
            q,ID,_=det.detectMarkers(img)
            return [(int(i),c.reshape(4,2)) for i,c in zip(ID.ravel(),q)] if ID is not None else []
        readers[short]=scan
    with tarfile.open(RAW/('dataset-calib-'+d+'_512_16.tar'),'r') as z:
        index,ticks=read_index(z)
        for mode in spec:
            for name,engine in readers.items():
                t=time.monotonic();n=0;b=0;ok=0
                for tick in ticks[::17]:
                    out=[]
                    for c in [0,1]:
                        im=prepare(raw(z,index[tick,c]),mode)
                        counts=Counter(h[0] for h in engine(im))
                        out.append({x for x in range(36) if counts[x]==1})
                        n+=len(out[-1]);b+=sum(v for x,v in counts.items() if x not in out[-1])
                    ok+=len(out[0]&out[1])
                print(name,mode,n,b,ok,round(time.monotonic()-t,2),flush=True)
    a.close()
if __name__=='__main__':trial()
