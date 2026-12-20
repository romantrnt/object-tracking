"""Bound minimum contact tilt over a continuous cone and all triangle interiors.

A capsule's spine has distance s in [a,b] along unit vector u, measured from
a fixed socket centre O. For a surface point P with d=norm(P-O), collision
is possible if the direction points within acos((s^2+d^2-r^2)/(2ds))
of P-O. The widest half-angle occurs at s=clip(sqrt(d^2-r^2),a,b).
The smallest tilt from +Z is the polar angle less this half-angle, clipped
at zero. For each triangle a ball around its centroid encloses it. Expand
the capsule radius by the ball radius for a lower bound. Also bound the polar angle from the highest vertex and a support line in XY and the half angle from a support plane in XYZ. The centroid
itself gives an upper bound. Refine triangles with a competitive lower
bound. Infinite values mean no intersection with this surface point at
any tilt. This computes a geometric limit on nominal triangulated surfaces.
"""
from fixture import *
from seats import mesh
from register import pool,held,geometry,bootstrap
EPS=.00002 # numerical clearance guard in mm, in addition to spatial subdivision
TARGET=.25 # angular bracket width in degrees
def theta(x,a,b,r):
    d=norm(x,axis=-1)
    s=np.clip(np.sqrt(np.maximum(0,d*d-r*r)),a,b)
    ang=np.arctan2(np.hypot(x[:,0],x[:,1]),x[:,2])
    alpha=np.arccos(np.clip((d*d+s*s-r*r)/(2*np.maximum(d,1e-16)*s),-1,1))
    theta=np.rad2deg(np.maximum(0.,ang-alpha))
    return np.where((d+r>=a)&(d-r<=b),theta,np.inf)
def subdivide(tri):
    x,y,z=tri[:,0],tri[:,1],tri[:,2]
    xy,xz,yz=(x+y)*.5,(x+z)*.5,(y+z)*.5
    return np.concatenate([np.stack(s,axis=1) for s in [(x,xy,xz),(xy,y,yz),(xz,yz,z),(xy,yz,xz)]])
def sector_lb(points,c,a,b,r):
    # A linear functional on a triangle attains its extrema at the vertices.
    # The radial and angular bounds can use different support planes.
    D=norm(c,axis=1)
    dxy=norm(c[:,:2],axis=1)
    mind=np.maximum(0,np.einsum('nki,ni->nk',points,c).min(1)/np.maximum(D,1e-14))
    low=np.maximum(0,np.einsum('nki,ni->nk',points[:,:,:2],c[:,:2]).min(1)/np.maximum(dxy,1e-14))
    high=norm(points[:,:,:2],axis=2).max(1)
    z=points[:,:,2].max(1)
    angle=np.arctan2(np.where(z>=0,low,high),z)
    # Widest possible half-angle over all d >= mind, attained at or beyond
    # tangency to the near spherical cap. Beyond tangency half-angle decreases.
    d=np.maximum(mind,np.sqrt(a*a-r*r))
    s=np.clip(np.sqrt(np.maximum(0,d*d-r*r)),a,b)
    alpha=np.arccos(np.clip((d*d+s*s-r*r)/(2*d*s),-1,1))
    return np.where(mind<=b+r,np.rad2deg(np.maximum(0,angle-alpha)),np.inf)
def contact(tri,centre,rad,origin,a,b,r):
    # Discard balls outside the global swept radial band.
    ds=norm(centre-origin,axis=1)
    can=(ds<=b+r+rad+EPS)&(ds>=a-r-rad-EPS)
    ids=np.flatnonzero(can)
    center=centre[ids]-origin
    radius=rad[ids]
    active=None;upper=181.
    witness=None
    for k in range(23):
        if k:
            center=active.mean(1)
            radius=np.sqrt(np.square(active-center[:,None,:]).sum(2).max(1))
        lo=theta(center,a,b,r+radius+EPS)
        hi=theta(center,a,b,r-EPS)
        l=float(min(lo.min(),upper));q=int(np.argmin(hi))
        if hi[q]<upper:upper=float(hi[q]);witness=center[q].copy()
        if l>=upper-TARGET or upper==0.:
            return l,upper,k
        keep=lo<upper
        if not keep.any():return upper,upper,k
        cand=(tri[ids[keep]]-origin) if k==0 else active[keep]
        lb=np.maximum(lo[keep],sector_lb(cand,center[keep],a,b,r+EPS))
        minval=min(float(lb.min()),upper)
        if upper-minval<=TARGET:return minval,upper,k
        cand=cand[lb<upper]
        if not len(cand):return upper,upper,k
        if len(cand)>180000:return minval,upper,k # retain the wider bound instead of exhausting memory
        active=subdivide(cand)
    raise ValueError(('did not converge',l,upper))
def source(ref):
    folder=base/'runs'/ref
    if not folder.exists():folder=base/'results'/ref
    return folder
def run(name,ref,cast):
    source0=source(ref);sample=source(cast)
    q,x,info=batches()
    _,plans=geometry(q)
    dst=begin(name,source_ref=ref,source_cast=cast,tolerance_degrees=TARGET,eps_mm=EPS,method='adaptive triangle bounds',seed=160907,
        inputs={k.name:sha(k.read_bytes()) for k in [source0/'seats.csv',sample/'clear.csv',sample/'setup.json']})
    specs=json.loads((sample/'setup.json').read_text())['capsule_start_end_radius_mm']
    with (source0/'seats.csv').open() as f:tar=list(csv.DictReader(f))
    with (sample/'clear.csv').open() as f:checks=list(csv.DictReader(f))
    p=np.array([[float(z['cad_'+key]) for key in 'xyz'] for z in tar])[3:]
    t=mesh(data/'measurement_artifact_STL/Artifact.STL')
    pts=t['xyz'].reshape(-1,3).astype(float)
    v=np.c_[203-pts[:,0],pts[:,2]-5,pts[:,1]-7].reshape(-1,3,3)
    center=v.mean(1);rad=np.sqrt(np.square(v-center[:,None,:]).sum(2).max(1))
    assert np.allclose(theta(np.array([[0.,0.,10.],[10.,0.,0.],[0.,0.,-10.]]),2.5,40,1.25),[0,90-np.degrees(np.arcsin(.125)),180-np.degrees(np.arcsin(.125))])
    bounds=[]
    for i,pt in enumerate(p):
        z=dict(point=i+1)
        for k,spec in specs.items():
            lo,hi,steps=contact(v,center,rad,pt,*spec)
            z[k+'_low']=lo;z[k+'_high']=hi;z[k+'_depth']=steps
        z['low']=min(z['shaft_low'],z['grip_low'])
        z['high']=min(z['shaft_high'],z['grip_high'])
        for row in checks:
            if int(row['point'])!=i+1:continue
            if int(row['tilt'])<z['low']:
                assert int(row['settings'])-int(row['union_clear'])-int(row['union_unknown'])==0
            if row['tilt']=='0' and int(row['union_clear'])==1:assert z['high']>0.
        print(i+1,round(z['low'],4),round(z['high'],4),flush=True)
        bounds.append(z)
    table(dst/'cones.csv',bounds)
    choices=[]
    for limit in [-1,0,5,10,15,20,25,30,35,40,45,50,55,60]:
        available=set(i+3 for i,a in enumerate(bounds) if a['low']>limit)
        ranked=[(j,s,c) for j,(s,c) in enumerate(plans) if set(c)<=available]
        d=dict(requirement=limit,available=len(available),candidates=len(set(pool)&available),n=len(ranked))
        if ranked:
            j,s,c=ranked[0]
            d.update(ids=' '.join(str(i-2) for i in c),rank=j+1,expected=s)
            a=fit(x,q,c)[:,held]-q[held]
            for key in ('HoloLens','RealSense'):
                mask=[i for i,z in enumerate(info) if z['system']==key]
                d[key]=stats(a[mask])['rms']
        choices.append(d)
    table(dst/'choices.csv',choices)
    assert all(0<=a['low']<=a['high']<=180 for a in bounds)
    print('max bracket',max(a['high']-a['low'] for a in bounds))
    finish(dst)
if __name__=='__main__':run(*sys.argv[1:])
