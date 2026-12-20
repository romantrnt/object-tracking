"""Sealed data readers and rigid geometry. Coordinates in mm. Points are rows."""
from fetch import *
from datetime import datetime,timezone
from collections import Counter
import csv,re,shutil,io,platform
import numpy as np
import scipy
from scipy.spatial.transform import Rotation
from numpy.linalg import norm
from contextlib import redirect_stdout,chdir
def table(name,rows):
    with name.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def dump(p,o):p.write_text(json.dumps(o,indent=1,sort_keys=True,allow_nan=False)+'\n')
def begin(name,**config):
    assert re.fullmatch(r'T[A-Z]-[A-Za-z0-9-]+',name) and __debug__
    inp=check()
    folder=base/'runs'/name
    folder.mkdir(parents=True,exist_ok=False)
    code=folder/'source';code.mkdir()
    for p in sorted(here.iterdir()):
        if p.is_file() and p.suffix in ('.py','.json','.md') and p.name!='record.py':shutil.copyfile(p,code/p.name)
    dump(folder/'setup.json',dict(data=doi,catalog=inp,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                                  start=datetime.now(timezone.utc).isoformat(timespec='seconds'),**config))
    return folder
def finish(folder):
    dump(folder/'manifest.json',{str(p.relative_to(folder)):sha(p.read_bytes()) for p in sorted(folder.rglob('*')) if p.is_file()})
    print('Sealed',folder.name,sha((folder/'manifest.json').read_bytes()))
def read(p):
    a=np.loadtxt(p)
    assert a.shape==(39,3) and np.isfinite(a).all()
    return a
def batches():
    q=read(data/'input_points/qualified_points.txt')
    info=[];tracks=[];count=Counter()
    for k in sorted(meta):
        if not k.endswith('.txt') or k.startswith('input_points'): continue
        system,op,n,rot,dist,op2=re.fullmatch(r'(HoloLens|RealSense)_partecipant([123])/(\d\d)_(180|0)(min|max|mx)([123]).txt',k).groups()
        assert op==op2
        if dist=='mx':
            assert k=='RealSense_partecipant1/04_0mx1.txt'
            dist='max'
        info.append(dict(system=system,operator=int(op),run=int(n),angle_deg=int(rot),distance=dist))
        tracks.append(read(data/k))
        count[system,op,rot,dist]+=1
    assert len(count)==24 and set(count.values())=={5}
    return q,np.stack(tracks),info
def unit(x):return x/norm(x,axis=-1,keepdims=True)
def local(pts):
    # Project the third point onto the plane orthogonal to x (Gram-Schmidt).
    u=pts-pts[...,0:1,:]
    x=unit(u[...,1,:])
    y=unit(u[...,2,:]-x*np.sum(u[...,2,:]*x,axis=-1,keepdims=True))
    R=np.stack((x,y,np.cross(x,y)),axis=-1)
    r=u@R
    assert np.allclose(np.linalg.det(R),1,atol=2e-14) and (r[...,2,1]>0).all()
    assert abs(r[...,0,:]).max()<1e-11 and abs(r[...,1,1:]).max()<1e-11
    return r
def stats(e):
    d=norm(e,axis=-1).ravel()
    return dict(n=len(d),mean=float(d.mean()),sd=float(d.std(ddof=1)),rms=float(np.sqrt(np.mean(d*d))),
                p50=float(np.median(d)),p95=float(np.quantile(d,.95)),p99=float(np.quantile(d,.99)),peak=float(d.max()),
                above20=int((d>20).sum()))
def fit(x,y,c):
    # Proper Kabsch transform on rows x...N3 to one reference yN3.
    f=x[...,list(c),:];g=y[list(c)]
    a=f.mean(axis=-2,keepdims=True);b=g.mean(axis=-2,keepdims=True)
    u,s,v=np.linalg.svd((f-a).swapaxes(-1,-2)@(g-b))
    assert (s[...,1]>1e-8).all()
    u[...,:,2]*=np.sign(np.linalg.det(u@v))[...,None]
    r=u@v
    assert np.allclose(np.linalg.det(r),1)
    return (x-a)@r+b
def check_fit(x,y,c,aligned):
    a=x[list(c)].mean(0);b=y[list(c)].mean(0)
    # Independent Davenport eigenproblem. Accumulate (L(y)-R(x))^T (L(y)-R(x))
    # for pure point quaternions, then take the smallest eigenvector.
    M=np.zeros((4,4))
    for p,q in zip(x[list(c)]-a,y[list(c)]-b):
        u,v,w=q+p
        D=np.array([[0.,*(p-q)],[q[0]-p[0],0.,-w,v],[q[1]-p[1],w,0.,-u],[q[2]-p[2],-v,u,0.]])
        M+=D.T@D
    quat=np.linalg.eigh(M)[1][:,0]
    alt=Rotation.from_quat(np.roll(quat,-1)).apply(x-a)+b
    diff=float(np.max(abs(alt-aligned)))
    assert diff<2e-8,diff
    return diff
