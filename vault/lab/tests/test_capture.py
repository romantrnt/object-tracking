"""Reject corrupt time, key, orientation and continuity in memory. Never touches stored data."""
import numpy as np
import pytest
from capture import decode
from navigation import standard
def test_corrupt():
    prior=np.r_[np.zeros(9),1.]
    rows=[(0,0,'initial',prior)]+[(j,j,'imu',np.zeros(6)) for j in range(1,421)]
    cfg=standard('chain','ranges')
    decode(rows,cfg)
    for bad in [rows[1:],rows[:110]+rows[111:],rows[:110]+rows[109:],
                rows+[(420,421,'i',np.r_[np.zeros(6),1.])],rows+[(420,416,'l',np.zeros(7))],
                rows+[(420,410,'u',np.r_[np.ones(8),-1.])]]:
        with pytest.raises(ValueError):decode(bad,cfg)
