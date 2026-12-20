"""Robustness to an assumed envelope around either capsule. This is not a fit to scanner residuals."""
from cones import *
def run_sensitivity(name,ref,cast,angular):
    origin=source(angular)
    q,x,info=batches()
    _,plans=geometry(q)
    dst=begin(name,nominal=angular,tc=ref,tm=cast,uncertainty_mm=[0,.1,.25,.5],method='inflate both capsule radii, fixed socket centre',eps=EPS,target_deg=TARGET)
    specs=json.loads((source(cast)/'setup.json').read_text())['capsule_start_end_radius_mm']
    with (source(ref)/'seats.csv').open() as f:tar=list(csv.DictReader(f))
    with (origin/'cones.csv').open() as f:bounds=list(csv.DictReader(f))
    p=np.array([[float(z['cad_'+key]) for key in 'xyz'] for z in tar])[3:]
    t=mesh(data/'measurement_artifact_STL/Artifact.STL')
    pts=t['xyz'].reshape(-1,3).astype(float)
    v=np.c_[203-pts[:,0],pts[:,2]-5,pts[:,1]-7].reshape(-1,3,3)
    center=v.mean(1);rad=np.sqrt(np.square(v-center[:,None,:]).sum(2).max(1))
    cones=[];choices=[]
    for eps in [0.,.1,.25,.5]:
        e={}
        for k in pool:
            pt=p[k-3]
            if eps>0 and e_old[k][1]>0:
                u=[contact(v,center,rad,pt,a,b,r+eps) for a,b,r in specs.values()]
                low=min(row[0] for row in u);high=min(row[1] for row in u)
                assert low<=e_old[k][1]+1e-7,(k,low,e_old[k][1])
                high=min(high,e_old[k][1])
            elif eps==0:
                low,high=[float(bounds[k-3][j]) for j in ['low','high']]
            else:low=high=0.
            e[k]=(low,high)
            cones.append(dict(extra_mm=eps,point=k-2,low=low,high=high))
        for t in [0,5,10,15,20,25,30,35,40,45]:
            valid={k for k,(lo,hi) in e.items() if lo>t}
            poss={k for k,(lo,hi) in e.items() if hi>t}
            ok=[(j+1,s,c) for j,(s,c) in enumerate(plans) if set(c)<=valid]
            d=dict(extra_mm=eps,max_tilt=t,certified=len(ok),possible=sum(set(c)<=poss for _,c in plans))
            if ok:
                j,s,c=ok[0]
                d.update(rank=j,controls=' '.join(str(k-2) for k in c),expected=s)
                dif=fit(x,q,c)[:,held]-q[held]
                for key in ('HoloLens','RealSense'):
                    mask=[i for i,z in enumerate(info) if z['system']==key]
                    d[key]=stats(dif[mask])['rms']
            choices.append(d)
            if t==10: print(d,flush=True)
        e_old=e
    table(dst/'robust.csv',choices);table(dst/'bounds.csv',cones)
    finish(dst)
if __name__=='__main__':run_sensitivity(*sys.argv[1:])
