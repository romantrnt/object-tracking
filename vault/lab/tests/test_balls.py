import numpy as np
from returns_check import balls
def test_regular():
    x=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],float)
    observed=balls(x).r_mm.to_numpy()
    np.testing.assert_allclose(observed,[0,np.sqrt(2),np.sqrt(8/3),np.sqrt(3)],atol=1.e-10)
    np.testing.assert_allclose(balls(x+[500,-800,140]).r_mm,observed,atol=1.e-10)
def test_degenerate():
    x=np.array([[1,1,1],[1,1,1],[2,1,1],[3,1,1]],float)
    np.testing.assert_allclose(balls(x).r_mm,[0,0,.5,1],atol=1.e-10)
