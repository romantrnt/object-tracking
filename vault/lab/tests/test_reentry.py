from reentry import *

def test_witness():
    u=np.arange(21)*.24
    z=wrap(u+.8)[:,None]
    q=z.copy();q[9:12]=np.nan
    a,g=roll(q,'released')
    np.testing.assert_allclose(a[:12,0],u[:12],atol=1e-9)
    np.testing.assert_allclose(a[12:,0]-u[12:],.72,atol=1e-9)
    assert len(g)==1 and g[0]['missed']==3 and g[0]['packet']==13
    for key in POLICIES[1:]:np.testing.assert_allclose(roll(q,key)[0].ravel(),u,atol=1e-9)
    # A real extra winding is lost by the shortest branch.
    h=wrap(1.1*np.arange(21)+.31)[:,None]
    h[9:12]=np.nan
    for key in ('project','slope5'):np.testing.assert_allclose(roll(h,key)[0].ravel(),np.arange(21)*1.1,atol=1e-9)
    assert np.isclose(roll(h,'short')[0][-1,0],22-2*np.pi)

def test_independent_erasures():
    t=np.arange(46)
    z=wrap(np.stack([t*.14,np.sin(.31*t),t*.1],axis=1))
    m=roll(z,'released')[0]
    for key in POLICIES:np.testing.assert_allclose(roll(z,key)[0],m,atol=1e-11)
    for r in gaps(1,z,m).iloc[::23].itertuples():
        j=int(r.return_packet)-1
        b=z.copy();b[r.last_packet:j]=np.nan
        for key in POLICIES:
            u,_=roll(b,key)
            assert np.isclose(np.max(abs(u[j]-m[j]))*MM,getattr(r,key))

def test_branch_is_a_set():
    from branches import candidates
    n,q=candidates(np.array([[5.,29.,35.]]),np.array([.01,.03,.05]),.65,4.)
    assert n.tolist()==[[1,0,0],[1,1,2],[1,2,2]]
    assert q[0,0]==5.
