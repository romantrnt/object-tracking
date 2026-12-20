"""Independent checks for the web ABI. Resolve the real bytes from the offline rebuild."""
import subprocess,json
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,ROOT,folder,dump,sha,NODES,norm,unit,mv,get,hit
from geometry import occulted
from camera import fixtures
SEED=251120
def imu_ref(t,p,e,b,a,v):
    # Integrate one piece at a time, in XZ. A change of acceleration at the endpoint only affects the sample.
    t=np.clip(t,0,2)
    def oriented(theta):
        x=np.deg2rad(theta);c,s=np.cos(x),np.sin(x)
        return np.array([[c,-s],[s,c]])
    S=oriented(p).T;F=oriented(p+e)
    def measure(u):return S@[u,9.80665]+np.array([b,0.])
    def reconstruct(u):return F@measure(u)-[0.,9.80665]
    v=np.array([v,v]);x=np.zeros(2)
    for left,right,u in [(0.,.5,a),(.5,1.5,0.),(1.5,2.,-a)]:
        h=max(0.,min(t,right)-left)
        dv=np.array([reconstruct(u)[0],u])*h
        x+=(v+.5*dv)*h;v+=dv
    u=a if t<.5 else (0. if t<1.5 or t>=2 else -a)
    return [*measure(u),*reconstruct(u),v[0],x[0],u,v[1],x[1],reconstruct(0.)[0]]
def run():
    out=folder('abi');rng=np.random.default_rng(SEED)
    pose=rng.uniform([0,0,0,-180,-80,-360,0],[10,9.9,3,180,80,360,.35],(2048,7))
    pose=np.vstack([pose,[[5,5,1.5,y,p,r,.18] for y in [0,30,70,90,180,360] for p in [-90,0,90] for r in [0,180]]])
    rot=rng.uniform(-np.pi,np.pi,(1024,6))
    imu=rng.uniform([-.1,-90,-2,-.1,-3,-.5],[2.1,90,2,.1,3,.5],(1024,6));imu[:8,0]=[-.1,0,.499999,.5,1.5,1.99,2,3]
    pp=rng.uniform([0,0,0],[10,10,3],(4096,3));kind=rng.integers(0,3,len(pp));off=rng.integers(0,512,len(pp))
    data=dict(pose=pose,rot=rot,imu=imu,los=np.column_stack([pp,kind,np.tile([5.,3.4,6.,2.4],(len(pp),1)),off]),
        alpha=rng.uniform([.002,-10,.1,0],[.1,10,18,3],(1024,4)))
    raw=subprocess.run(['node',str(ROOT/'tools/abi.cjs')],input=json.dumps({k:v.tolist() for k,v in data.items()}),
          text=True,stdout=subprocess.PIPE,check=True)
    d=json.loads(raw.stdout)
    position=pose[:,:3];R=Rotation.from_euler('ZXY',pose[:,3:6]*[-1,1,1],degrees=True)
    D=R.as_matrix()[...,1];P=position+pose[:,6,None]*D
    M=np.asarray(d['pose'],float);wall=hit(P,D)
    assert np.array_equal(np.isfinite(wall[:,0]),np.isfinite(M[:,13]))
    expected=np.c_[P,D,wall[:,0],np.where(np.isfinite(wall[:,0]),10.,np.nan),wall[:,1],R.as_quat()]
    T=np.where(np.isfinite(wall[:,0]),(10.-P[:,1])/np.where(D[:,1]>1e-8,D[:,1],np.nan),np.nan)
    wanted=np.c_[expected,T]
    reference=np.array([imu_ref(*x) for x in imu])
    def angles(v):return Rotation.from_euler('ZXY',v*[-1,1,1])
    geodesic=(angles(rot[:,:3]).inv()*angles(rot[:,3:])).magnitude()*180/np.pi
    vis=np.ones((len(pp),9),bool)
    for i,hy in [(1,.035),(2,.23)]:
        vis[kind==i]=~occulted(pp[kind==i,None],NODES,half=[3.,hy,1.2])
    mask=(vis.astype(int)@(1<<np.arange(9)))&~off
    np.testing.assert_array_equal(d['visibility'],mask)
    for result,baseline in zip(d['slices'],get(RUN/'reference/layouts.json')['slices'],strict=True):
        assert result==baseline['counts']
    t,v,minimum,beta=data['alpha'].T
    alpha=t/(t+1/(2*np.pi*(minimum+beta*abs(v))))
    tests={'pose':(M,wanted),'rotation_deg':(d['rotation'],geodesic),'imu':(d['strapdown'],reference),'alpha':(d['alpha'],alpha)}
    summary={};pack=data.copy()
    for key,(actual,expected) in tests.items():
        np.testing.assert_allclose(actual,expected,atol=1e-9,rtol=0,equal_nan=True)
        summary[key]=dict(rows=len(actual),finite=int(np.isfinite(expected).sum()),max_abs=np.nanmax(abs(actual-expected)))
        pack[key+'_wasm']=actual;pack[key+'_ref']=expected
    np.savez_compressed(out/'cases.npz',**pack,visibility=d['visibility'],independent_mask=mask)
    pattern=np.array(d['layout'])
    _,_,_,axial,local,_,_=fixtures()
    np.testing.assert_array_equal(pattern[:,0],axial)
    np.testing.assert_allclose(np.rad2deg(np.arctan2(local[:,2],local[:,0]))%360,pattern[:,1])
    for count,center,remaining,mask in d['grips']:
        free=(abs(axial-center)>18)&(np.arange(8)<count)
        assert remaining==free.sum() and mask==free@(1<<np.arange(8))
    pd.DataFrame(d['grips'],columns=['installed','center_pct','free','mask']).to_csv(out/'grips.csv',index=False)
    dump(out/'summary.json',dict(seed=SEED,sha256=sha(RUN/'reference/engine.wasm'),comparisons=summary,
        masks=len(pp),valid_hits=int(np.isfinite(M[:,13]).sum()),slices=d['slices'],grip_checks=len(d['grips']),
        unit_note='Column groups preserve the Rust export units. Pose inputs in m and deg. rotation_error takes radians. Null results indicate invalid intersections.'))
    print(get(out/'summary.json'))
if __name__=='__main__':run()
