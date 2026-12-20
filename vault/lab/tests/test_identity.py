import numpy as np
from pixels import assign
def test_missing_label():
    loc=np.array([[0.,0.,0.],[.2,.1,.01],[.05,-.035,.011],[.001,.003,.008],[-.10,.1,.014]])
    p=np.array([[3.,4.,1.],[5.,3.,1.]])
    q=p[:,None]+loc
    good=np.ones((2,5),bool)
    good[0,1]=False;good[1,4]=False
    q[~good]=np.nan
    q[0,[0,2]]=q[0,[2,0]]
    predicted,r,ok,label,*_=assign(q,good,loc)
    assert ok.all()
    np.testing.assert_array_equal(label,[[0,2],[-1,-1]])
    np.testing.assert_allclose(predicted,p,atol=1.e-13,rtol=0)
