"""Separate Open3D interpreter. Nominal CAD in mm. Descriptive synthetic clearance experiment."""
from fetch import *
import open3d as o
import numpy as np
import csv, shutil, datetime, platform, re
from numpy.linalg import norm
def unit(v):return v/norm(v,axis=-1,keepdims=True)
def load(ref):
    assert re.fullmatch('TC-[A-Za-z0-9-]+',ref)
    source=base/'runs'/ref
    if not source.exists():source=base/'results'/ref
    seats=source/'seats.csv'
    seal=sha(seats.read_bytes())
    original=data/'measurement_artifact_STL/Artifact.STL'
    a=np.memmap(original,mode='r',offset=84,dtype=[('normal','<f4',3),('xyz','<f4',(3,3)),('extra','<u2')])
    assert len(a)==999686
    pts=a['xyz'].reshape(-1,3)
    # Nominal basis of the reference triangle, in the order L1, L2, L3.
    v=np.c_[203-pts[:,0],pts[:,2]-5,pts[:,1]-7].astype('f4')
    idx=np.arange(len(v),dtype='uint32').reshape(-1,3)
    scene=o.t.geometry.RaycastingScene(nthreads=2)
    assert scene.add_triangles(o.core.Tensor(v),o.core.Tensor(idx))==0
    with seats.open() as f:rows=list(csv.DictReader(f))
    p=np.array([[float(z['cad_'+key]) for key in 'xyz'] for z in rows])
    assert len(p)==39 and np.allclose(p[:3],[[0,0,0],[198,0,0],[0,198,0]],atol=.001)
    return scene,v,p,seal
def cast(scene,x,d):
    return scene.cast_rays(o.core.Tensor(np.c_[x,np.broadcast_to(d,x.shape)].astype('f4')),nthreads=2)
def distances(scene,points):
    return scene.compute_distance(o.core.Tensor(points.astype('f4')),nthreads=2).numpy().copy()
def table(path,rows):
    with path.open('x') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def shade(scene,v,p,dst):
    # Orthographic view with scale set by mesh bounds, no perspective size change.
    cam=unit(np.array([-1.38,-.83,1.64]))
    right=unit(np.cross([0.,0.,1.],cam))
    up=unit(np.cross(cam,right))
    mat=np.stack([right,-up,cam],axis=1)
    q=v[::3]@mat
    low=q.min(0);high=q.max(0)
    unit_px=(high[0]-low[0])/1200
    nx=1250;ny=int(np.ceil((high[1]-low[1])/unit_px))+50
    o2=(high[:2]+low[:2])/2
    t,u=np.meshgrid(np.arange(nx),np.arange(ny))
    P=np.stack(((t.ravel()-(nx-1)/2)*unit_px+o2[0],(u.ravel()-(ny-1)/2)*unit_px+o2[1],np.full(nx*ny,470.)),1)@mat.T
    res=cast(scene,P,-cam)
    d=res['t_hit'].numpy().copy();ids=np.isfinite(d)
    pos=P[ids]-cam*d[ids,None];normal=res['primitive_normals'].numpy()[ids].copy()
    normal[(normal@cam)<0]*=-1
    light=unit(np.array([-.65,.4,1.]))
    value=.47+.29*np.clip(normal@light,0,1)+.19*np.clip(normal@cam,0,1)
    visible=np.zeros(len(pos))
    # Fixed angular quadrature for local shadows.
    for j in range(12):
        az=j*2.39996322972865;z=(j+.5)/12;w=np.sqrt(1-z*z)
        direction=np.array([w*np.cos(az),w*np.sin(az),z])
        D=cast(scene,pos+normal*.015,direction)['t_hit'].numpy().copy()
        visible+=(D<24)*(normal@direction>0)
    value-=.28*visible/12
    intensity=np.zeros(nx*ny,dtype='uint8');intensity[ids]=np.clip(value*255,20,249).astype('uint8')
    depth=d.reshape(ny,nx).copy();depth[~np.isfinite(depth)]=700
    edges=(abs(np.diff(depth,axis=1,prepend=700))>1.75)|(abs(np.diff(depth,axis=0,prepend=700))>1.75)
    image=intensity.reshape(ny,nx);image[edges&(image>0)]=69
    pixels=((p@mat)[:,:2]-o2)/unit_px+[(nx-1)/2,(ny-1)/2]
    rays=cast(scene,p+.01*cam,cam);vis=(rays['t_hit'].numpy()>500)
    np.savez_compressed(dst/'view.npz',shading=image,centers_px=pixels,visible=vis,mm_per_pixel=unit_px,cam=cam)
    print('Projection',nx,ny,'centres in view',int(vis.sum()),'of 39',flush=True)
def capsule(scene,orig,dirs,L,R,r):
    #  1 blocked, 0 clear, -1 unresolved. Unsigned surface distance is 1-Lipschitz.
    # A close sampled centre is evidence of surface intersection. A gap at all
    # samples greater than spacing/2 excludes it anywhere on the segment.
    status=-np.ones(len(dirs),int);best=np.full(len(status),np.inf)
    # Sample endpoints first. Double density only for segments near the boundary.
    for step in (6.,1.,.2,.04):
        idx=np.where(status<0)[0]
        if not len(idx):break
        t=np.linspace(L,R,int(np.ceil((R-L)/step))+1)
        h=t[1]-t[0];eps=.0005
        for u in np.array_split(idx,max(1,int(np.ceil(len(idx)*len(t)/180000)))):
            coords=orig[u,None,:]+dirs[u,None,:]*t[None,:,None]
            distance=distances(scene,coords.reshape(-1,3)).reshape(len(u),-1).min(1)
            best[u]=np.minimum(best[u],distance)
            status[u[best[u]<r-eps]]=1
            status[u[best[u]>r+h*.5+eps]]=0
    return status
def run(ref,name):
    assert __debug__ and re.fullmatch('TM-[A-Za-z0-9-]+',name)
    source=check()
    scene,v,p,sh=load(ref)
    dst=base/'runs'/name;dst.mkdir(parents=True,exist_ok=False)
    (dst/'source').mkdir()
    for k in ['fetch.py','v2.json',Path(__file__).name]:shutil.copyfile(here/k,dst/'source'/k)
    specs=dict(shaft=[2.5,40.,1.25],grip=[48.,130.,10.])
    meta=dict(source=source,qualified_input=sh,open3d=o.__version__,numpy=np.__version__,python=platform.python_version(),
        capsule_start_end_radius_mm=specs,axis='tilt from plate normal Z, azimuth from +X toward +Y',
        sample='36 seats, vertical once, 10 to 80 degrees every 10, 72 equally spaced azimuths each',
        caveat='Nominal holder collision envelope only. The coincident ball and socket surface is intentionally excluded. No user, force, wall or optical visibility.',
        date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
    (dst/'setup.json').write_text(json.dumps(meta,indent=1)+'\n')
    shade(scene,v,p,dst)
    p=p[3:]
    # A collision-free union is connected to the free interior of the seat, so
    # its components cannot hide wholly within a solid without crossing its shell.
    seat_d=distances(scene,p)
    assert abs(seat_d-2.5).max()<.01,(seat_d.min(),seat_d.max())
    angles=np.array([(0,0)]+[(t,a) for t in range(10,81,10) for a in range(0,360,5)])
    theta,phi=np.radians(angles).T
    dirs=np.c_[np.sin(theta)*np.cos(phi),np.sin(theta)*np.sin(phi),np.cos(theta)]
    orig=np.repeat(p,len(dirs),axis=0);beam=np.tile(dirs,(len(p),1))
    thin=cast(scene,orig,beam)['t_hit'].numpy().copy()
    print('Directions',len(beam),'centre rays intersecting',int((thin<=130.).sum()),'nearest',min(thin),flush=True)
    shaft=capsule(scene,orig,beam,*specs['shaft'])
    grip=capsule(scene,orig,beam,*specs['grip'])
    combined=np.where((shaft==1)|(grip==1),1,np.where((shaft==0)&(grip==0),0,-1))
    assert not np.any((combined==0)&(thin<130))
    for tag,values in [('shaft',shaft),('grip',grip),('union',combined)]:
        print(tag,np.unique(values,return_counts=True),flush=True)
    rows=[];detail=[]
    for i in range(len(p)):
        mask=slice(i*len(dirs),(i+1)*len(dirs))
        for t in range(0,81,10):
            u=angles[:,0]==t
            row=dict(point=i+1,tilt=t,settings=int(u.sum()),thin=int((thin[mask][u]>130).sum()))
            for k,vec in [('shaft',shaft),('grip',grip),('union',combined)]:
                row[k+'_clear']=int((vec[mask][u]==0).sum())
                row[k+'_unknown']=int((vec[mask][u]<0).sum())
            rows.append(row)
    table(dst/'clear.csv',rows)
    np.savez_compressed(dst/'all.npz',azimuth_tilt=angles[:,::-1],points=p,first_hit_mm=thin,shaft=shaft,grip=grip,both=combined)
    (dst/'manifest.json').write_text(json.dumps({str(f.relative_to(dst)):sha(f.read_bytes()) for f in sorted(dst.rglob('*')) if f.is_file()},indent=1)+'\n')
    print('Sealed',name,sha((dst/'manifest.json').read_bytes()))
if __name__=='__main__':run(*sys.argv[1:])
