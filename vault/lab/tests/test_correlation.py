import numpy as np
from sqrt_filter import initialize,HPOSE,update,rot_jac
def test_measured_covariance():
    rng=np.random.default_rng(194)
    x=initialize(np.zeros((1,3)),np.zeros((1,3)),np.eye(3)[None])
    residual=.001*rng.normal(size=(1,6))
    C=.002*rng.normal(size=(6,6))
    V=C@C.T+np.eye(6)*1e-6
    y,nis,_=update(x,HPOSE[None],residual,np.linalg.cholesky(V))
    P=x.root[0]@x.root[0].T
    S=HPOSE@P@HPOSE.T+V
    K=np.linalg.solve(S,HPOSE@P).T
    dx=K@residual[0]
    J=np.eye(15);J[6:9,6:9]=rot_jac(dx[None,6:9])[1][0]
    Pc=J@(P-K@S@K.T)@J.T
    np.testing.assert_allclose(Pc,y.root[0]@y.root[0].T,rtol=0,atol=2.e-17)
    np.testing.assert_allclose(dx[:3],y.p[0],rtol=0,atol=1.e-16)
    np.testing.assert_allclose(nis.item(),residual[0]@np.linalg.solve(S,residual[0]),rtol=1.e-12)
