import numpy as np
from scipy.spatial.transform import Rotation
from axial import project,fields,BASE,R0,check_channels,norm

def test_signed_axis_nullspace_and_sign():
    p=.123*BASE
    for phi in range(-175,181,5):
        pose=R0@Rotation.from_euler('y',phi,degrees=True).as_matrix()
        np.testing.assert_allclose(fields(p,pose),fields(p,R0),atol=1e-13,rtol=0)
    flip=R0@np.diag([1,-1,-1])
    np.testing.assert_allclose(fields(p,flip),-fields(p,R0))
    np.testing.assert_array_equal(fields(p,flip,2,True),fields(p,R0,2,True))
    d=check_channels()
    assert len(d)==28 and set(d['rank'])=={5,6}

def test_valid_intersection_and_cheirality():
    assert project(.5,90,13)[-1]=='parallel'
    assert project(5,0,0,flip=True)[-1]=='behind'
    assert project(5,45,30)[-1]=='ok'
    assert project(5,45.1,90)[-1]=='outside'
    t,d,q,state=project(5,0,[0,180],12,.3)
    np.testing.assert_allclose(norm(t[1]-t[0]),.024)
    np.testing.assert_allclose(norm(q[0]-q[1]),2*(.012+4.82*np.tan(np.pi/600)))
    _,_,q,s=project(5,0,[0,91,180,301])
    np.testing.assert_allclose(q,np.tile([5.,10.,1.5],(4,1)))
