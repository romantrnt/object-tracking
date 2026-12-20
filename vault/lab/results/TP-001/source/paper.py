"""Check the released code and independent formulas against Tables 4–5. CC BY 4.0 data."""
from fixture import *
import runpy
paper={
    'HoloLens':([-0.3086,-0.0811,-0.2215,2.7111],[1.9589,2.2577,1.4633,1.9680],.327,[3.988,4.563,3.009,5.071],[8284.39,11004.8,4622.84,8361.68]),
    'RealSense':([-1.3143,-1.0154,1.2672,4.1643],[2.3204,3.1273,1.8917,2.3998],.143,[4.891,6.370,4.067,6.800],[11624.6,21114.5,7725.97,12433.6])}
def release():
    # Read and inspect this exact v2 script before using runpy. Its packaged loop
    # targets one folder. The normalized data tree leaves that loop empty.
    fn=data/'local_coordinate_differences.py'
    assert sha(fn.read_bytes())=='16c5fa7b84102640e9631447cc2ff9343cc2a986ac235f82137f813908856266'
    with chdir(data),redirect_stdout(io.StringIO()) as output:r=runpy.run_path(str(fn))
    assert not output.getvalue()
    return r
def run(name):
    folder=begin(name,units='mm',error='measured minus qualified in right-handed frame',reference='Tables 4-5, A7-A14',run='literal functions plus independent orthogonal frame')
    q,x,info=batches()
    funcs=release()
    def author(a):
        return funcs['transform_coordinates'](a,*funcs['create_reference_system'](a))
    errors=[];audits=[];conditions=[];detail=[]
    for i,a in enumerate(x):
        u,d=funcs['calculate_differences_and_distances'](author(a),author(q))
        errors.append(u)
        assert np.allclose(norm(u,axis=1),d)
    e=(local(x)-local(q))[:,3:]
    np.testing.assert_allclose(e,-np.array(errors),rtol=0,atol=1e-10)
    np.testing.assert_allclose(norm(e*[1,-1,1],axis=2),norm(e,axis=2),rtol=0,atol=1e-12)
    # Invariance to two independent changes of observer.
    test=local(x@Rotation.from_rotvec([-.77,.3,.17]).as_matrix()+[2,56,-91])[:,3:]-local(q@Rotation.from_rotvec([.4,.38,-.17]).as_matrix()+[-10,3,8])[3:]
    assert abs(test-e).max()<1e-9
    print('det Eq.2 (literal)',-1,'det author',1,'max abs release plus independent (mm)',abs(e+errors).max())
    for i,row in enumerate(info):
        for h,err in enumerate(e[i],1):
            detail.append(dict(**row,point=h,dx=err[0],dy=err[1],dz=err[2],d=norm(err)))
    for system,(means,sds,res,U,ss) in paper.items():
        idx=np.array([t['system']==system for t in info])
        z=e[idx].reshape(-1,3)
        assert len(z)==2160
        print(system,'right handed, p-q',z.mean(axis=0),'Table 4',means)
        d=norm(z,axis=1)
        print(stats(z))
        for label,r in [('p-q',z),('q-p',-z),('printed_y',z*[1,-1,1]),('script_centimm',(-z).round(2)),('eq8_centimm',z.round(2))]:
            v=np.c_[r,norm(r,axis=1)]
            for j,axis in enumerate('xyzd'):
                values=v[:,j];m=values.mean();sd=values.std(ddof=1)
                for rounded in [False,True] if axis=='d' and 'centimm' not in label else [False]:
                    t=values.round(2) if rounded else values
                    m=t.mean();sd=t.std(ddof=1);u=2*np.sqrt(m*m/3+sd*sd+.002**2+res**2)
                    audits.append(dict(system=system,convention=label+('_rounded_d' if rounded else ''),axis=axis,mean=m,tab4_mean=means[j],
                        diff_mean=m-means[j],sd=sd,tab4_sd=sds[j],diff_sd=sd-sds[j],u_k2=u,tab5=U[j],diff_u=u-U[j],
                        sum_sq=(len(t)-1)*sd*sd,tab_A=ss[j],diff_sq=(len(t)-1)*sd*sd-ss[j]))
        for b,area in enumerate(['plane','tilted','convex','concave']):
            for setting in ('min','max'):
                mask=idx & np.array([v['distance']==setting for v in info])
                z0=e[mask,9*b:9*(b+1)]
                conditions.append(dict(system=system,area=area,distance=setting,**stats(z0)))
        rms1=np.sqrt(sum(v*v+2159/2160*w*w for v,w in zip(means[:3],sds[:3])))
        rms2=np.sqrt(means[3]**2+2159/2160*sds[3]**2)
        assert abs(rms1-rms2)<.0001
    table(folder/'triples.csv',detail);table(folder/'paper.csv',audits);table(folder/'cells.csv',conditions)
    finish(folder)
if __name__=='__main__':run(sys.argv[1])
