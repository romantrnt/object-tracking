from dataclasses import replace
from itertools import product
import numpy as np
from opaque import Pose,decide,correlation,weights,examples

def test_components_and_age():
    for p,q,a,b in product([False,True],repeat=4):
        d=decide(Pose('test',valid_p=p,valid_q=q,tracked_p=a,tracked_q=b))
        assert (d['read_position'],d['read_orientation'])==(p,q)
        assert d['preview_ray']==(p and q)
        assert not d['independent_update'] and not d['eligible_for_release_checks']
    allowed={p.case for p in examples() if decide(p)['independent_update']}
    assert allowed=={'qualified','at_limit'}
    assert decide(Pose('future',request_ms=500))['optical_age_ms'] is None
    raw=next(p for p in examples() if p.case=='qualified')
    assert not decide(replace(raw,optical_ms=float('nan')))['independent_update']
    assert not decide(replace(raw,origin='runtime'))['independent_update']

def test_flat_ci_and_extremes():
    for n in [1,2,10,60]:
        for rho,shared in [(0.,0.),(.7,.45),(.99,.85),(1.,1.)]:
            C=correlation(n,rho,shared)
            w=weights(C)
            assert np.allclose(w['naive'][0],w['ci'][0])
            assert w['joint'][1]<=w['ci'][1]+1e-12
            for name,(gain,var) in w.items():
                assert np.isclose(gain.sum(),1)
                if name!='naive':assert gain@C@gain<=var+1e-12
            if shared==1:assert np.isclose(w['joint'][1],1)
            elif shared==0 and rho==0:assert np.isclose(w['joint'][1],1/(n+1))
