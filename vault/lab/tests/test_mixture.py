from mixture import *
from scipy.integrate import quad_vec
from scipy.stats import norm as gaussian
def test_marginal():
    # Independent integration. Use a correlated two-observation burst in a 1 m toy scene.
    groups=np.array([[0.,0.],[1.,0.],[1.,1.]])
    prior=np.array([.65,.25,.10])
    S=np.array([[[.006,.002],[.002,.008]]])
    Y=np.array([[.13,.09]])
    m,V,w=moments(Y,S,groups,prior)
    def f(b):
        y=Y-b*groups
        density=prior*np.exp(-.5*(y*np.linalg.solve(S[0],y.T).T).sum(1))*gaussian.pdf(b,loc=MU,scale=TAU)
        return np.array([density,density*b,density*b*b])
    values,error=quad_vec(f,0,np.inf,epsabs=1e-11)
    assert error<1e-9
    den=values[0].sum()
    first=values[1]@groups/den
    second=(groups.T*values[2])@groups/den
    np.testing.assert_allclose(w[0],values[0]/den,atol=1e-12)
    np.testing.assert_allclose(m[0],first,atol=1e-12)
    np.testing.assert_allclose(V[0],second-np.outer(first,first),atol=1e-12)
def test_tail_psd():
    y=np.linspace(-1.,1.,41)[:,None]*np.ones((1,9))
    S=np.broadcast_to(np.eye(9)*.06**2,(41,9,9))
    m,V,w=moments(y,S)
    np.testing.assert_allclose(w.sum(1),1.,atol=1e-12)
    assert (m>=0).all() and np.min(np.linalg.eigvalsh(V))>-1.e-12
    assert w[-1,-1]>.999 and w[0,0]>.99
def test_clean_prior():
    np.testing.assert_allclose(WEIGHT.sum(),1)
    _,z=create('chain',3)
    x=sf.initialize(z.p0,z.v0,z.r0)
    m=z.range_m[0]
    a=mixture(x,m,'flat')[0];b=mixture(x,m)[0]
    np.testing.assert_allclose(a.p,b.p)
    np.testing.assert_allclose(a.r,b.r)
    dv=b.root@tr(b.root)-a.root@tr(a.root)
    assert np.linalg.eigvalsh(dv).min()>-1.e-14
