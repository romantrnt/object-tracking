"""Optional regeneration of camera-model.json with opencv-python 5.1 and NumPy.
Run from the repository root. The numerical study reads the frozen model by default.
"""
from dataclasses import dataclass
from pathlib import Path
from scipy.spatial.transform import Rotation
import cv2 as cv
import numpy as np
import json, sys

XY = np.array([[.6, .6], [9.4, .6], [9.4, 9.4], [.6, 9.4]])
NODES = np.vstack([np.column_stack([XY, [h]*4]) for h in (2.75, .65)]+[[[5.,5.,2.9]]])
def norm(x): return np.linalg.norm(x, axis=-1)
def unit(x): return x/norm(x)[...,None]
WIDTH,HEIGHT=1920,1200
K=np.array([[1370.,0.,962.],[0.,1376.,594.],[0.,0.,1.]])
D=np.array([-.174,.045,.0008,-.00055,0.])
SEED=440719
cv.setNumThreads(1)
def look(at,origin):
    front=unit(at-origin)
    up=np.array([0.,0.,1.]) if abs(front[2])<.99 else np.array([0.,1.,0.])
    right=unit(np.cross(front,up));down=np.cross(front,right)
    rot=np.stack([right,down,front])
    assert abs(np.linalg.det(rot)-1)<1e-12
    return rot

@dataclass
class Camera:
    K:np.ndarray
    D:np.ndarray
    C:np.ndarray
    a:np.ndarray
    def project(self,points):
        local=(points-self.a)@self.C.T
        flat=np.ascontiguousarray(local.reshape(-1,3),dtype=np.float64)
        pix=cv.projectPoints(flat,np.zeros(3),np.zeros(3),self.K,self.D)[0].reshape(*local.shape[:-1],2)
        valid=(local[...,2]>.3)&(pix>1).all(-1)&(pix<[WIDTH-1,HEIGHT-1]).all(-1)
        return pix,valid
def calibrate(rng):
    """One shared synthetic lens. Estimate intrinsics using an independent moving board."""
    board=np.mgrid[-4:5,-2.5:3.5].T.reshape(-1,2)*.04
    pts=np.column_stack([board,np.zeros(len(board))]).astype(np.float32)
    lens=Camera(K,D,np.eye(3),np.zeros(3))
    boards=[];images=[];poses=[]
    for attempt in range(200):
        c=rng.uniform([-.49,-.25,.82],[.49,.25,1.46])
        r=Rotation.from_euler('xyz',rng.uniform([-.55,-.55,-.45],[.55,.55,.45])).as_matrix()
        pixels,vis=lens.project(pts@r.T+c)
        if not vis.all():continue
        boards.append(pts.copy())
        images.append(np.float32(pixels+rng.normal(0,.12,pixels.shape)))
        poses.append(np.column_stack([r,c]))
        if len(images)==26:break
    assert len(images)==26
    rms,k,d,_,_=cv.calibrateCamera(boards,images,(WIDTH,HEIGHT),None,None,flags=cv.CALIB_FIX_K3)
    d=d.ravel()
    # A disjoint 3D survey. All stations calibrated before inserting the screen.
    known=rng.uniform([.5,.5,.35],[9.5,9.5,2.65],size=(340,3))
    # N9 looks nearly vertically down. Reserve an independent central survey volume.
    center=rng.uniform([4.2,4.35,.50],[5.8,5.65,1.75],size=(160,3))
    known=np.vstack([known,center])
    control=known+rng.normal(0,.0002,known.shape)
    truth=[];fit=[];stats=[]
    for i,a in enumerate(NODES):
        R=look(np.array([5.,5.,1.5]),a)
        cam=Camera(K,D,R,a)
        truth.append(cam)
        uv,mask=cam.project(known)
        uv+=rng.normal(0,.16,uv.shape)
        ok=mask&(norm(known-a)>1.)
        train=ok&(np.arange(len(known))%4!=0)
        test=ok&~train
        assert train.sum()>24 and test.sum()>8,(i+1,train.sum(),test.sum())
        ret,w,t=cv.solvePnP(control[train],uv[train],k,d,flags=cv.SOLVEPNP_ITERATIVE)
        assert ret
        C=cv.Rodrigues(w)[0]
        estimated=Camera(k,d,C,-C.T@t.ravel())
        fit.append(estimated)
        e=norm(estimated.project(control)[0]-uv)
        rmse=lambda m:np.sqrt((e[m]**2).mean())
        stats.append([i+1,int(train.sum()),int(test.sum()),rmse(train),rmse(test),norm(a-estimated.a)*1e3,
            Rotation.from_matrix(R@C.T).magnitude()*1e3])
    def encode(cams):
        return dict(K=cams[0].K.tolist(),D=cams[0].D.tolist(),
                    centres_m=[s.a.tolist() for s in cams],world_to_camera=[s.C.tolist() for s in cams])
    return dict(reference=encode(truth),survey=encode(fit),seed=SEED,stream=rng.bit_generator.state,
                opencv=cv.__version__,board_rms_px=rms,
                check_rms_px=[row[4] for row in stats])

if __name__=='__main__':
    cv.setNumThreads(1)
    data=calibrate(np.random.default_rng(SEED))
    path=Path('docs/camera-model.json')
    if sys.argv[1:]==['--write']:
        path.write_text(json.dumps(data,indent=2)+'\n')
    else:
        expected=json.loads(path.read_text())
        assert data['stream']==expected['stream']
        for key in ('survey','reference'):
            for field in expected[key]:
                np.testing.assert_allclose(data[key][field],expected[key][field],atol=2e-7,rtol=1e-7)
        print('Board, 9 station fits and centroid stream checked.')
