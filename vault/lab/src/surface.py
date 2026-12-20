"""Open3D CPU ray casting on synthetic wall surveys. Uses the isolated geometry interpreter."""
from pathlib import Path
import csv,os
import numpy as np
import open3d as o
from common import norm,unit,RUN,dump,folder
SEED=24158
def panel(nx,nz,fn,rng=None):
    x,z=np.meshgrid(np.linspace(0.,10.,nx+1),np.linspace(0.,3.,nz+1))
    y=fn(x,z)
    if rng is not None:y=y+rng.normal(0,.0018,y.shape)
    verts=np.stack([x,y,z],axis=-1).reshape(-1,3)
    origin=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    faces=np.vstack([origin[:,None]+delta for delta in [[0,1,nx+2],[0,nx+2,nx+1]]])
    return verts,faces
def depth(x,z):
    return 10.+.018*(x-5.)-.011*(z-1.5)+.050*np.sin(np.pi*x/10)*np.sin(np.pi*z/3)
def cast(P,D,*meshes):
    scene=o.t.geometry.RaycastingScene(nthreads=2)
    for n,(v,f) in enumerate(meshes):
        handle=scene.add_triangles(o.core.Tensor(v.astype('f4')),o.core.Tensor(f.astype('uint32')))
        assert handle==n
    raw=scene.cast_rays(o.core.Tensor(np.c_[P,D].astype('f4')),nthreads=2)
    t=raw['t_hit'].numpy().copy()
    mask=np.isfinite(t)&(t>1e-7)
    out=np.full_like(P,np.nan)
    out[mask]=P[mask]+t[mask,None]*D[mask]
    ids=raw['geometry_ids'].numpy().astype('int64')
    return out,np.where(mask,ids,-1),raw['primitive_ids'].numpy().astype('int64')
def analytic(P,D):
    # On these rays the depth residual increases strictly. Validate both bracket endpoints.
    low=np.zeros(len(P));high=np.full(len(P),14.)
    def residual(t):
        x,y,z=(P+t[:,None]*D).T
        return y-depth(x,z)
    assert (residual(low)<0).all() and (residual(high)>0).all()
    for i in range(56):
        mid=.5*(low+high);pos=residual(mid)>0
        high=np.where(pos,mid,high);low=np.where(pos,low,mid)
    H=P+mid[:,None]*D
    assert ((H[:,[0,2]]>=0)&(H[:,[0,2]]<=[10,3])).all()
    return H
def save_mesh(path,mesh):
    v,f=mesh
    m=o.geometry.TriangleMesh(o.utility.Vector3dVector(v),o.utility.Vector3iVector(f))
    m.compute_vertex_normals()
    rgb=np.array([[.15,.37,.59],[.86,.87,.82],[.72,.32,.18]])
    w=np.clip(1+(v[:,1]-10)/.11,0,2)
    m.vertex_colors=o.utility.Vector3dVector(np.stack([np.interp(w,[0,1,2],col) for col in rgb.T],axis=1))
    assert o.io.write_triangle_mesh(str(path),m,write_ascii=False)
    loaded=o.io.read_triangle_mesh(str(path))
    assert len(loaded.triangles)==len(f)
    return np.asarray(loaded.vertices).copy(),np.asarray(loaded.triangles).copy()
def run():
    out=folder('surface')
    data=np.load(RUN/'timing/fixed_gain.npz')
    P=data['truth'][:,:3]
    W=np.c_[data['true_wall'][:,0],np.full(len(P),10.),data['true_wall'][:,1]]
    D=unit(W-P)
    perfect=analytic(P,D)
    planar=panel(10,3,lambda x,z:x*0+10.)
    fine=save_mesh(out/'analytic-mesh.ply',panel(160,48,depth))
    measured=save_mesh(out/'survey-mesh.ply',panel(20,6,depth,np.random.default_rng(SEED)))
    flat,kind,_=cast(P,D,planar)
    assert (kind==0).all()
    np.testing.assert_allclose(flat,W,rtol=0,atol=3.e-6)
    finehit,kind,_=cast(P,D,fine)
    assert (kind==0).all()
    measuredhit,kind,ids=cast(P,D,measured)
    assert (kind==0).all()
    # An extra surface intercepts some rays before the intended target.
    shield=(np.array([[4.25,8.,0],[5.2,8.,0],[5.2,8.,1.85],[4.25,8.,1.85]]),np.array([[0,1,2],[0,2,3]]))
    mixed,selected,_=cast(P,D,measured,shield)
    at8=P+D*((8.-P[:,1])/D[:,1])[:,None]
    blocked=(at8[:,0]>=4.25)&(at8[:,0]<=5.2)&(at8[:,2]>=0)&(at8[:,2]<=1.85)
    assert 0<blocked.sum()<len(P)
    np.testing.assert_array_equal(blocked,selected==1)
    np.testing.assert_allclose(mixed[blocked],at8[blocked],atol=3.e-6,rtol=0)
    # Edge guards use explicit off-panel, parallel and reversed rays.
    origins=np.tile([5.,5.,1.5],(4,1));directions=unit(np.array([[0.,1.,0.],[1.,0.,0.],[0.,-1.,0.],[2.,1.,0.]]))
    guards,hits,_=cast(origins,directions,measured)
    np.testing.assert_array_equal(hits,[0,-1,-1,-1])
    series={};metrics=[]
    for label,h in [('flat',flat),('fine',finehit),('survey',measuredhit)]:
        tangential=1000*norm((h-perfect)[:,[0,2]])
        distance=1000*norm(h-perfect)
        series[label+'_xz_mm']=tangential
        series[label+'_3d_mm']=distance
        metrics.append(dict(model=label,samples=len(h),p95_xz_mm=np.percentile(tangential,95),peak_xz_mm=tangential.max(),
            p95_3d_mm=np.percentile(distance,95),peak_3d_mm=distance.max()))
    assert metrics[1]['peak_xz_mm']<.09
    np.savez_compressed(out/'hits.npz',origin=P,direction=D,flat=flat,fine=finehit,survey=measuredhit,reference=perfect,
        mixed=mixed,blocked=blocked,triangle=ids,ms=data['time_ms'],**series)
    np.savetxt(out/'survey-points.csv',measured[0],delimiter=',',header='x_m,y_m,z_m',comments='')
    with (out/'residuals.csv').open('w') as s:
        fields=['time_ms','blocked']+list(series)
        w=csv.writer(s);w.writerow(fields)
        w.writerows(zip(data['time_ms'],blocked.astype(int),*series.values()))
    dump(out/'audit.json',dict(open3d=o.__version__,synthetic=True,seed=SEED,summary=metrics,mesh_cells=[20,6],fine_cells=[160,48],
        survey_sigma_y_mm=1.8,blocked=int(blocked.sum()),valid_target=int((~blocked).sum()),guard_geometry=hits,plane_crosscheck_um=1e6*norm(flat-W).max(),
        surface='Y=10+0.018(X-5)-0.011(Z-1.5)+0.05sin(pi X/10)sin(pi Z/3). Units metres. Coordinate residual on XZ, not mesh arc length.',
        baffle='Y=8, X in [4.25,5.2], Z in [0,1.85]. Geometry 1 should suppress wall output.'))
    print('Open3D',o.__version__,'intercepted',int(blocked.sum()),'plane max (um)',norm(flat-W).max()*1e6)
    for rec in metrics:print(rec)
if __name__=='__main__':run()
