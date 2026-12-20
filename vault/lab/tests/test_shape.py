"""Controls for the published closest-point measure, clock mapping and fixed-frame holdout."""
import numpy as np
from shape import rigid,register,score_part,nearest_grid,Rotation,AXES,at
import pytest

def test_known_order():
    t=np.arange(0,2,.02)
    y=np.stack([.18*t,.04*np.sin(t*6),.01*t*t],axis=-1)
    q=Rotation.from_euler('ZYX',[1,-4,3],degrees=True).as_matrix()
    r=nearest_grid(y@q+[.8,-.14,.42],y)
    np.testing.assert_allclose(r['degrees'],[1,-4,3])
    assert np.max(r['e'])<1e-12 and np.percentile(np.linalg.norm(r['x'][::-1]-r['y'],axis=1),90)>.3
    assert np.linalg.det(AXES)==-1

def test_no_future_score_leak():
    t=np.arange(0,12,.01)
    ty=np.arange(-1,14,.004)
    y=np.c_[np.sin(2.4*ty),np.sin(.57*ty),np.sin(ty*6.71)]*.09
    b=np.array([.5,-.2,1.2])
    q=Rotation.from_rotvec([.4,.2,.2]).as_matrix()
    x=(at(ty,y,t+.0345)-b)@q.T
    a=dict(x=x,y=y,t=t,ty=ty)
    f=register(a,.4)
    assert abs(f['offset_s']-.0345)<1e-6 and abs(np.linalg.det(f['R'])-1)<1e-10
    np.testing.assert_allclose(f['R'],q,atol=1e-6)
    n=f['train_count'];mask=score_part(t,n)
    x[mask]+=100
    y[ty>=t[mask].min()-.61]-=100
    f2=register(a,.4)
    np.testing.assert_array_equal(f2['R'],f['R'])
    np.testing.assert_array_equal(f2['offset_s'],f['offset_s'])
    with pytest.raises(ValueError):at(ty,y,np.array([-5.]))
