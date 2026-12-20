"""Read the original binary mesh, estimate concave spherical seats and compare datums."""
from fixture import *
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment
def mesh(path):
    import struct
    with path.open('rb') as f:
        f.seek(80);count=struct.unpack('<I',f.read(4))[0]
    assert 84+50*count==path.stat().st_size
    return np.memmap(path,mode='r',offset=84,dtype=[('normal','<f4',3),('xyz','<f4',(3,3)),('extra','<u2')])
def centres(tris):
    # A facet on a concave sphere points roughly from its centroid to its centre.
    n=tris['normal'];p=tris['xyz']
    votes=p.mean(axis=1)+2.5*n
    cell,cnt=np.unique(np.round(votes,1),axis=0,return_counts=True)
    peaks=[]
    for k in np.argsort(-cnt):
        if cnt[k]<3000:break
        if len(peaks)==0 or norm(np.array(peaks)-cell[k],axis=1).min()>2:peaks.append(cell[k])
    assert len(peaks)==39
    d,k=cKDTree(peaks).query(votes,distance_upper_bound=.16)
    features=[]
    for i in range(len(peaks)):
        xyz=p[k==i].reshape(-1,3).astype(float)
        assert len(xyz)>30000
        # Vertex locations, not face-centre offsets, determine the final fit.
        u=xyz-xyz.mean(0)
        sol=np.linalg.lstsq(np.c_[2*u,np.ones(len(u))],np.sum(u*u,axis=1),rcond=None)[0]
        c=sol[:3]+xyz.mean(0)
        r=np.sqrt(sol[-1]+sol[:3]@sol[:3])
        peak=abs(norm(xyz-c,axis=1)-r).max()
        assert peak<.001 and abs(r-2.5)<.001,(peak,r,c)
        features.append((c,r,peak,int(len(xyz)//3)))
    return features
def analyze(name):
    q,x,info=batches()
    folder=begin(name,units='mm assumed from published fixture dimensions, STL has no intrinsic unit',radius_prior_mm=2.5,
        alignment='Controls from Fig. 8b only. One-to-one assignment of anonymous CAD seats with qualified positions. No touch measurements for assignment.')
    dims=[]
    for f in sorted((data/'measurement_artifact_STL').glob('*.STL')):
        a=mesh(f);pts=a['xyz'];ext=pts.max(axis=(0,1))-pts.min(axis=(0,1))
        dims.append(dict(file=f.name,triangles=len(a),x=ext[0],y=ext[1],z=ext[2]))
    table(folder/'bounds.csv',dims)
    a=mesh(data/'measurement_artifact_STL/Artifact.STL')
    features=centres(a);C=np.stack([c for c,r,m,n in features])
    # Fig. 8b. X from lower right toward upper right, Y left, Z out of the plate.
    # In the source mesh height is axis 1. L1 is nearest the planar seats.
    i=np.where(abs(C[:,1]-7)<.01)[0]
    assert len(i)==3
    corner=i[norm(C[i]-C[i].mean(0),axis=1).argmin()]
    other=[j for j in i if j!=corner]
    fixed=[corner,*sorted(other,key=lambda j:C[j,0])]
    assert np.allclose(C[fixed],[[203,7,5],[5,7,5],[203,7,203]],atol=.001)
    order=fixed+sorted(set(range(39))-set(fixed))
    est=local(C[order]);qual=local(q)
    D=norm(qual[:,None]-est[None,:],axis=2)
    ix,j=linear_sum_assignment(D)
    assert np.array_equal(ix,np.arange(39)) and (j[:3]==np.arange(3)).all()
    ranked=np.sort(D,axis=1)
    assert np.array_equal(j,D.argmin(axis=1))
    assert ranked[:,0].max()<ranked[:,1].min()*.12,(ranked[:,0].max(),ranked[:,1].min())
    ordered=[order[k] for k in j]
    nominal=est[j]
    rows=[]
    for k,l in enumerate(ordered):
        c,r,m,n=features[l];v=qual[k]-nominal[k]
        rows.append(dict(id='L'+str(k+1) if k<3 else str(k-2),
           area='reference' if k<3 else ('plane','tilted','convex','concave')[(k-3)//9],faces=n,
           radius=r,radial_peak=m,cad_x=nominal[k,0],cad_y=nominal[k,1],cad_z=nominal[k,2],
           x=qual[k,0],y=qual[k,1],z=qual[k,2],dx=v[0],dy=v[1],dz=v[2],d=norm(v),next=ranked[k,1]))
    table(folder/'seats.csv',rows)
    controls=[0,1,2];test=np.arange(3,39)
    cases=[]
    for rule in ['frame','rigid']:
        def align(y):return local(y) if rule=='frame' else fit(y,nominal,controls)
        N=align(nominal);Q=align(qual);A=align(x)
        err=(Q-N)[test]
        print('qualified - CAD',rule,stats(err))
        cases.append(dict(method=rule,system='qualification',against='CAD',**stats(err)))
        for system in ['HoloLens','RealSense']:
            ids=[i for i,z in enumerate(info) if z['system']==system]
            for label,ref in [('CAD',N),('scanner',Q)]:
                # When using the scanner frame as reference use its own measured
                # triangle for both operands. A product of fits need not be optimal.
                dif=A[ids]-ref
                if label=='scanner' and rule=='rigid':dif=fit(x[ids],qual,controls)-qual
                cases.append(dict(method=rule,system=system,against=label,**stats(dif[:,test])))
    table(folder/'impact.csv',cases)
    print('minimum competing seat',ranked[:,1].min(),'max matched',ranked[:,0].max(),'max tessellation radial residual',max(r['radial_peak'] for r in rows))
    finish(folder)
if __name__=='__main__':analyze(sys.argv[1])
