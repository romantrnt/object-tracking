"""Pass identical contiguous mono8 arrays to OpenCV or an unmodified AprilTag 3 detector."""
from pathlib import Path
import ctypes as ct
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
ROOT=Path(__file__).resolve().parents[2]
LIB=ct.CDLL(str(ROOT/'.runtime/markers/bridge.so'))
P,I=ct.c_void_p,ct.c_int
LIB.start_scanner.argtypes=[ct.c_float,I,I];LIB.start_scanner.restype=P
LIB.end_scanner.argtypes=[P];LIB.end_scanner.restype=None
LIB.read_tags.argtypes=[P,P,I,I,P,I];LIB.read_tags.restype=I
def codebook(family):
    return cv.aruco.getPredefinedDictionary(getattr(cv.aruco,'DICT_'+family))
def bitmap(family,k,w=240):
    return cv.aruco.generateImageMarker(codebook(family),k,w)
class April:
    def __init__(self,scale=1,bits=2,minimum=5):
        self.ptr=LIB.start_scanner(scale,bits,minimum);assert self.ptr
    def __call__(self,p):
        assert p.flags.c_contiguous and p.ndim==2 and p.dtype==np.uint8
        a=np.empty((1024,11),np.float64)
        n=LIB.read_tags(self.ptr,p.ctypes.data,p.shape[1],p.shape[0],a.ctypes.data,len(a))
        assert 0<=n<=len(a)
        return [(int(r[0]),r[3:].reshape(4,2),int(r[1]),r[2]) for r in a[:n]]
    def close(self):
        LIB.end_scanner(self.ptr);self.ptr=None
class Open:
    def __init__(self,family,refine=False):
        p=cv.aruco.DetectorParameters()
        if refine:p.cornerRefinementMethod=cv.aruco.CORNER_REFINE_SUBPIX
        self.impl=cv.aruco.ArucoDetector(codebook(family),p)
    def __call__(self,p):
        q,ids,_=self.impl.detectMarkers(p)
        if ids is None:return []
        return [(int(k),x.reshape(4,2).astype(float),None,None) for x,k in zip(q,ids.flatten())]
    def close(self):pass
if __name__=='__main__':
    family='APRILTAG_36h11'
    for decoder in [April(),April(2),Open(family),Open(family,True)]:
        for id in [17,42]:
            p=np.pad(bitmap(family,id,120),40,constant_values=255)
            for i in range(4):
                hits=decoder(np.ascontiguousarray(np.rot90(p,i)))
                if not i and id==17:print(decoder.__class__.__name__,hits)
                assert len(hits)==1 and hits[0][0]==id,(id,i,hits)
        decoder.close()
    print('Two IDs, all four rotations, four readers.')
