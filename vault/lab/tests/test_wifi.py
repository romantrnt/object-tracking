from wifi import *
import pytest

def test_signed_counter():
    ticks=[2147482994,-2147474307,-2147464307]
    np.testing.assert_allclose(elapsed(ticks),[0,.009995,.019995])
    with pytest.raises(ValueError):elapsed([4,2,7])
    with pytest.raises(ValueError):elapsed([4,4,7])

def test_gain_and_disjoint():
    t=np.arange(1000)/100.
    a=4+np.sin(np.arange(52)[None,:]*.03+np.arange(1000)[:,None]*.01)
    p,q=cuts(t,1.)
    assert q[-1]==1000 and np.all(q[:-1]==p[1:]) and len(q)==10
    v=packet_features(a,t)
    w=packet_features(a*(1.5+.2*np.sin(t))[:,None],t+7)
    np.testing.assert_allclose(np.array(v)[3:],np.array(w)[3:],atol=1.e-10)
