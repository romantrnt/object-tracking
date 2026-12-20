from clusters import *
from scipy.stats import chi2
def test_replay_separately():
    truth,z=create('chain',n=5,root=54804)
    x=prior(z)
    f,_=faults(5)
    y=z.range_m.copy()
    y[STEPS]+=f['joint']
    cfg=replace(standard('chain','ranges'),hard=True)
    ref=replay(replace(z,range_m=y,imu=z.imu[:349]),cfg)
    end,tip,rejected,joint,scalar,_=sequence(x,z,y[STEPS],'hard')
    np.testing.assert_allclose(tip,np.stack([s.tip() for s in ref[0][149:]]),rtol=0,atol=2e-11)
    for a,b in zip(end,ref[0][-1]):np.testing.assert_allclose(a,b,rtol=0,atol=1e-11)
    np.testing.assert_equal(rejected.sum(2),ref[2][154::10])
    obs=np.array([m[3] for m in ref[3]]).reshape(-1,9,5).transpose(0,2,1)
    np.testing.assert_allclose(scalar,obs,rtol=0,atol=2e-11)
def test_blocks_and_invariance():
    _,z=create('chain',n=4)
    x=sf.initialize(z.p0,z.v0,z.r0)
    H,y,S,_,J,U=linear(x,z.range_m[0])
    for i in range(9):
        v,h=sf.range_model(x.p,x.r,NODES[i])
        np.testing.assert_allclose(H[:,i],h[:,0],atol=1e-14)
        np.testing.assert_allclose(y[:,i],z.range_m[0,:,i]-v,atol=1e-14)
    np.testing.assert_allclose(J,sf.update(x,H,y,np.full(9,SIG))[1],rtol=1e-12)
    a=correct(x,z.range_m[0],'oracle',np.ones_like(y,dtype=bool))[0]
    for p,q in zip(a,x):np.testing.assert_allclose(p,q,atol=1e-14)
    f,perm=faults(32)
    for i in range(4):
        k=WEST[i]
        np.testing.assert_equal(f['joint'][:,perm[i],k],f['shuffled'][:,:,k])
