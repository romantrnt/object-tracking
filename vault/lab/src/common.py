"""Filesystem, experiment constants, transparent formats. No study code is imported."""
import hashlib, json, os, re
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT
REPO=ROOT/'reference'
BUILT=ROOT/'.runtime'/'original'
COMMIT='5e98fcf37e4c6dd621b0ee91a004971c18347181'
RUN_ID=os.getenv('OT_RUN','results')
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}',RUN_ID):raise ValueError('Invalid run ID')
RUN=ROOT/'results' if RUN_ID=='results' else ROOT/'runs'/RUN_ID
XY=np.array([[.6,.6],[9.4,.6],[9.4,9.4],[.6,9.4]])
NODES=np.vstack([np.column_stack([XY,[h]*4]) for h in [2.75,.65]]+[[[5.,5.,2.9]]])
G=np.array([0.,0.,-9.80665])
TIP=np.array([0.,.18,0.])
TAG=np.array([0.,-.08,0.])

def folder(name):
    if RUN_ID=='results' or (RUN/'manifest.json').exists():raise FileExistsError('Sealed run. Start a new run.sh ID.')
    out=RUN/name
    out.mkdir(parents=True,exist_ok=True)
    return out

def dump(path,obj):
    def cast(v):
        if isinstance(v,np.ndarray):return v.tolist()
        if isinstance(v,np.generic):return v.item()
        if isinstance(v,Path):return str(v)
        raise TypeError(str(type(v)))
    Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False,default=cast)+'\n')

def get(path):return json.loads(Path(path).read_text())

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def norm(vec):return np.linalg.norm(vec,axis=-1)
def unit(vec):return vec/norm(vec)[...,None]
def mv(m,x):return (m@x[...,None])[...,0]
def tr(m):return m.swapaxes(-1,-2)
def skew(x):
    return np.einsum('...i,ijk->...jk',x,np.cross(np.eye(3)[:,None],np.eye(3)[None]).transpose(0,2,1))

def hit(p,d):
    """Forward ray -> bounded XZ wall. Invalid hits are NaN."""
    dy=d[...,1]
    t=np.divide(10.-p[...,1],dy,out=np.full_like(dy,np.nan,dtype=float),where=dy>1e-8)
    uv=(p+t[...,None]*d)[...,[0,2]]
    good=(t>0)&(uv>=0).all(-1)&(uv<=[10,3]).all(-1)
    return np.where(good[...,None],uv,np.nan)
