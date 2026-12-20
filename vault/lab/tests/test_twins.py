import numpy as np
from common import TAG,norm
from twins import histories
from sensitivity import args,rows,numerical

def test_same_history_and_prior_limit():
    t=np.arange(201)/100
    for lever in [TAG,np.zeros(3)]:
        for rate in [.05,.5,3]:
            a=histories(t,rate,lever)
            for k in ['specific_force','reported_gyro','ranges_m']:
                np.testing.assert_allclose(*a[k],atol=1e-12,rtol=0)
            np.testing.assert_allclose(a['center_m'][0,0],a['center_m'][1,0])
            dv=norm(a['v_mps'][0,0]-a['v_mps'][1,0])
            assert np.isclose(dv,2*norm(lever)*np.deg2rad(rate))
            np.testing.assert_allclose(norm(a['wall_xz_m'][0]-a['wall_xz_m'][1]),10*np.tan(np.deg2rad(rate*t)),atol=1e-12)
def test_scaled_columns():
    inputs=args('rich',.5)
    for name in ['single','triangle','free_arm']:
        A,_=rows(name,inputs)
        np.testing.assert_allclose(A,numerical(name,inputs),atol=3e-6,rtol=0)
