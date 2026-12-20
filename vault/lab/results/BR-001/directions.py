"""Counterexamples and geometry controls for direct bearings, relative phase and anonymous reflections."""
import math,sys,re,shutil,platform
import numpy as np
import pandas as pd
import scipy
from scipy.spatial.transform import Rotation
from common import ROOT,unit,norm,mv,tr,hit,TIP,G,NODES,sha,dump
from datetime import datetime,timezone
SEED=610728
C=299792458.
LAM=C/5.8e9
P=np.array([5.,5.,1.5])
X,Y,Z=np.eye(3)
DEG=np.pi/180
def forward(A,p,R):
    v=p-A
    w=unit(v)
    return (-w,mv(tr(R),w),norm(v)/C)
def ray(p,R):
    d=mv(R,Y)
    tip=p+mv(R,TIP)
    return tip,hit(tip,d)
def bearing_demo(out):
    # Eq. 20 convention. The AP and body directions have opposite signs.
    A=NODES[-1]
    base=forward(A,P,np.eye(3))
    twist=np.arange(-15,15.001,.25)
    R=Rotation.from_rotvec(twist[:,None]*Z*DEG).as_matrix()
    obs=forward(A,P,R)
    assert all(np.allclose(a,b,rtol=0,atol=1.e-14) for a,b in zip(obs,base))
    t,h=ray(P,R)
    assert np.isfinite(h).all()
    assert np.max(abs(h[:,0]-(5-5*np.tan(twist*DEG))))<1e-12
    j,k=np.flatnonzero(abs(twist)==1)
    print('same observations at ±1 deg, tip and wall separation mm',1e3*norm(t[j]-t[k]),1e3*norm(h[j]-h[k]))
    pd.DataFrame(dict(yaw_deg=twist,range_m=np.full(len(twist),base[2]*C),body_x=obs[1][:,0],body_y=obs[1][:,1],body_z=obs[1][:,2],
        tip_x=t[:,0],tip_y=t[:,1],wall_x=h[:,0],wall_z=h[:,1])).to_csv(out/'family.csv',index=False)
    # Independent code paths. One vector returns a minimal rotation irrespective of actual twist.
    est,res=Rotation.align_vectors(-base[0],base[1])
    assert res<1e-14 and est.magnitude()<1e-12
    assert np.linalg.matrix_rank(np.outer(*base[:2]))==1
def wahba(world,body,weights):
    H=np.einsum('mi,nmj,m->nij',world,body,weights)
    U,s,Vt=np.linalg.svd(H)
    U[:,:,2]*=np.sign(np.linalg.det(U@Vt))[:,None]
    return U@Vt
def testbearings(out,n):
    r=np.random.default_rng(SEED)
    # The centre, survey and applied direction convention are exact. No world-pose observations given to the solver.
    R=Rotation.from_rotvec(r.uniform(-10,10,size=(n,1))*Z*DEG).as_matrix()
    noise=r.normal(size=(n,4,3))
    ref,screen=ray(P,R)
    delta=Rotation.from_rotvec(.2*DEG*Z).as_matrix()
    data=[];comparison=[];maximum=0.
    def run(name,ang,a,b,sigma=.2,fault='clean'):
        nonlocal maximum
        world=np.array([a,a,b,b])
        truth=mv(tr(R)[:,None],world)
        sense=truth.copy()
        if fault=='linear':
            # An accelerating IMU is read as though it only observed gravity. This is a directional-error test.
            sense[:,2:]=mv(tr(R)[:,None],unit(-G+1.5*X))
        if fault=='mount':sense=mv(delta,sense)
        observed=unit(sense+sigma*DEG*(noise-sense*np.sum(noise*sense,axis=2,keepdims=True)))
        F=sum(np.eye(3)-np.outer(v,v) for v in world)
        rank=np.linalg.matrix_rank(F,tol=1e-10)
        eigen=np.linalg.eigvalsh(F)
        if rank<3:
            data.append(dict(trial=name,angle_deg=ang,fault=fault,sd_deg=sigma,rank=rank,weak_eigen=eigen[0],n=n,
                             issued=0,good=0,invalid=n,withheld=n))
            return
        weights=np.ones(4)
        Q=wahba(world,observed,weights)
        for idx in range(8):
            result,rms=Rotation.align_vectors(world,observed[idx],weights=weights)
            maximum=max(maximum,norm((result.as_matrix()-Q[idx]).ravel()))
        t,h=ray(P,Q)
        rot=Rotation.from_matrix(tr(Q)@R).magnitude()/DEG
        tip=norm(t-ref)*1e3
        wall=norm(h-screen)*1e3
        miss=~np.isfinite(wall)
        wall[miss]=np.inf
        failed=(tip>20)|(wall>50)
        def p(v,u=.95):return np.quantile(v,u,method='inverted_cdf')
        data.append(dict(trial=name,angle_deg=ang,fault=fault,sd_deg=sigma,rank=rank,weak_eigen=eigen[0],n=n,
            issued=n,good=int((~failed).sum()),invalid=miss.sum(),withheld=0,attitude_p95_deg=p(rot),tip_p95_mm=p(tip),
            wall_p50_mm=p(wall,.5),wall_p95_mm=p(wall),outside_wall=miss.sum(),
            local_weak_sd_deg=sigma/np.sqrt(eigen[0]),over50=int((wall>50).sum())))
        if name=='two' and fault=='clean' and sigma==.2 and ang in [2,30,90]:
            comparison.append(pd.DataFrame(dict(angle_deg=ang,draw=np.arange(n),wall_mm=wall,tip_mm=tip,attitude_deg=rot)))
    for a in [0,1,2,5,10,15,30,45,60,75,90,105,120,150,165,175,178,179,180]:
        b=math.sin(a*DEG)*X-math.cos(a*DEG)*Z
        for sd in [.2,1.]:run('two',a,-Z,b,sigma=sd)
        if a in [2,30,90]:run('two',a,-Z,b,fault='mount')
    # One horizontal bearing perpendicular to gravity. Accelerometer direction carries a different failure mode.
    for fault in ('clean','linear'):run('vertical',90,Y,Z,fault=fault)
    assert maximum<1e-10,maximum
    t=pd.DataFrame(data)
    print('Wahba max matrix difference from SciPy',maximum)
    print(t.query('sd_deg==0.2 and angle_deg in (2,30,90)')[['trial','fault','angle_deg','good','wall_p95_mm','attitude_p95_deg']].round(3).to_string(index=False))
    t.to_csv(out/'bearings.csv',index=False)
    pd.concat(comparison).to_csv(out/'draws.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    return maximum
def cross(v):
    return np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]])
def phase(out):
    # Direct and reflected paths consistently expressed at the linearization point.
    line=np.array([-X,0*X,X])
    ring=np.array([-X-Z,X-Z,X+Z,-X+Z])/np.sqrt(2)
    source=Y
    sets=dict(rich=np.array([-X,X,-Z,Z,-Y]),level=np.array([X,-X,-Y,unit(X-Y)]),one=np.array([X]))
    rows=[];sig=.05 # rad per path phase increment, before subtracting shared direct term
    for mode,d in sets.items():
        N=d-source
        for antenna,unit_points in [('centre',np.zeros((1,3))),('line',line),('square',ring)]:
            for radius in ((0.,) if antenna=='centre' else (.01,.03,.06)):
                points=unit_points*radius
                B=np.vstack([np.hstack((np.eye(3),-cross(a))) for a in points])
                J=np.kron(np.eye(len(points)),N)@B*2*np.pi/LAM
                def measure(x):
                    R=Rotation.from_rotvec(x[3:]).as_matrix()
                    return (((points@(R-np.eye(3)).T+x[:3])@N.T)*(2*np.pi/LAM)).ravel()
                h=1e-6
                Jn=np.column_stack([(measure(u*h)-measure(-u*h))/(2*h) for u in np.eye(6)])
                assert np.max(abs(J-Jn))<1e-7
                for model in ('shared','diagonal'):
                    cov=sig**2*((np.eye(len(N))+np.ones((len(N),len(N)))) if model=='shared' else np.eye(len(N))*2)
                    S=np.kron(np.eye(len(points)),cov)
                    rank=np.linalg.matrix_rank(J,tol=1e-8)
                    if mode=='rich':assert rank==dict(centre=3,line=5,square=6)[antenna]
                    rec=dict(paths=mode,model=model,shape=antenna,radius_mm=1000*radius,phase_rows=len(J),design_rank=rank,
                        direction_rank=np.linalg.matrix_rank(N),max_deriv_error=np.max(abs(J-Jn)))
                    if rank==6:
                        V=np.linalg.inv(J.T@np.linalg.solve(S,J))
                        W=np.hstack((np.eye(3),-5*cross(Y)))[[0,2]]
                        rec.update(weak_angle_sd_deg=np.sqrt(np.linalg.eigvalsh(V[3:,3:]).max())/DEG,
                            pos_rms_mm=1000*np.sqrt(np.trace(V[:3,:3])),
                            wall_rms_mm=1000*np.sqrt(np.trace(W@V@W.T)))
                    rows.append(rec)
    q=pd.DataFrame(rows)
    print(q.query("paths=='rich' and model=='shared' and shape=='square'")[['radius_mm','design_rank','weak_angle_sd_deg','wall_rms_mm']].round(3).to_string(index=False))
    q.to_csv(out/'phase.csv',index=False)
def anonymous(out):
    # Unbound entry with identical body attitudes and parallel motion, two centres 0.6 m apart.
    # Give the receiver the exact sorted path lengths and rates, much more than an activity detector.
    t=np.arange(241)*.01
    centres=P+np.array([-.30,.30])[:,None,None]*X+np.sin(2*t)[:,None]*.52*Y+np.sin(1.3*t)[:,None]*.12*Z
    velocity=1.04*np.cos(2*t)[:,None]*Y+.156*np.cos(1.3*t)[:,None]*Z
    accel=-2.08*np.sin(2*t)[:,None]*Y-.2028*np.sin(1.3*t)[:,None]*Z
    f=np.broadcast_to(accel-G,centres.shape)
    assert np.array_equal(f,f[::-1])
    H=hit(centres+TIP,np.broadcast_to(Y,centres.shape))
    assert np.allclose(norm(H[0]-H[1]),.6)
    rows=[];traces=[]
    for layout,tx,receivers in [('mirror',np.array([5.,0.,1.1]),np.array([[5,10,1.1],[5,10,2.4],[5,0,2.7]])),
                                 ('spread',NODES[-1],NODES[:-1])]:
        for idx,rx in enumerate(receivers):
            left=centres-tx;right=centres-rx
            d=norm(left)+norm(right)
            rate=((unit(left)+unit(right))*velocity).sum(-1)
            assert np.max(abs((d[:,2:]-d[:,:-2])/.02-rate[:,1:-1]))<.0005
            # Return tuples, sorted by distance then speed. Deterministic ties are resolved by the secondary key.
            def observable(dist,speed):
                buf=np.stack((dist,speed),axis=-1)
                return np.take_along_axis(buf,np.lexsort((speed,dist),axis=0)[...,None],axis=0)
            same=np.max(abs(observable(d,rate)-observable(d[::-1],rate[::-1])))
            assert same==0
            if layout=='mirror':assert np.max(abs(d[1]-d[0]))<1e-12
            else:assert np.max(abs(d[1]-d[0]))>.1
            rows.append(dict(layout=layout,rx=idx,tx_m=tx.tolist(),rx_m=rx.tolist(),max_pair_delta=same,
                       labelled_range_gap_m=np.max(abs(d[0]-d[1])),labelled_peak_gap_Hz=np.max(abs(rate[0]-rate[1]))/LAM,
                       wall_separation_mm=600))
            a=observable(d,rate)
            traces.append(pd.DataFrame(dict(layout=layout,rx=idx,time_s=t,d1_m=a[0,:,0],d2_m=a[1,:,0],
                      f1_Hz=-a[0,:,1]/LAM,f2_Hz=-a[1,:,1]/LAM)))
    pd.DataFrame(rows).to_csv(out/'anonymous.csv',index=False)
    pd.concat(traces).to_csv(out/'anonymous-traces.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
def main(key):
    assert re.fullmatch(r'BR-[A-Za-z0-9-]+',key)
    out=ROOT/'runs'/key;out.mkdir(exist_ok=False,parents=True)
    bearing_demo(out);error=testbearings(out,8192);phase(out);anonymous(out)
    dump(out/'setup.json',dict(utc=datetime.now(timezone.utc).isoformat(),seed=SEED,n=8192,room_m=[10,10,3],p=P,tip=TIP,
         clock='Anonymous example includes both endpoints, dt 10 ms. Unambiguous body time. Stationary twist family has no clock error.',
         convention='Body to world. Direct link sign per Chi et al. eq.20. Body direction noise is isotropic tangent SD, one Gaussian perturbation per acquisition then normalization.',
         faults='Mount rotates all measured directions by 0.2 deg around body z. Linear adds 1.5 m/s^2 on world x to the accelerometer. Nominal gravity magnitude 9.80665.',
         phase='Hypothetical 5.8 GHz. Local differential path phases, known directions, no integer uncertainty. 0.05 rad per path increment. Identical marginal variance for the diagonal comparison.',
         limitations='Controlled equations only. Exact centre, known link pairing, no path switches or shadow loss. No CSI recordings, radios or device identification data.',
         max_scipy_difference=error,versions=[platform.python_version(),np.__version__,scipy.__version__,pd.__version__]))
    shutil.copyfile(__file__,out/'directions.py')
    dump(out/'manifest.json',{str(f.relative_to(out)):sha(f) for f in sorted(out.rglob('*')) if f.is_file()})
    print('Sealed',key,sha(out/'manifest.json'))
if __name__=='__main__':main(sys.argv[1])
