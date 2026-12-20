"""Exhaustive phase scan over a 40 ms period. Ignore acquisition, failures, compute jitter and noise."""
import itertools
import pandas as pd
import numpy as np
def ages(exposure,delay,sweep=0,s_delay=2):
    def last(k,p,lag):
        return (k-lag-p)//4*4+p
    return [10*(k-max(last(k,exposure,delay),last(k,sweep,s_delay))) for k in range(4)]
def phases():
    rows=[]
    for modes in ('single','common'):
        choices=itertools.permutations(range(4),2) if modes=='single' else [(k,k) for k in range(4)]
        for i,j in choices:
            a=ages(i,1);b=ages(j,1+(modes=='common'))
            gap=40 if modes=='common' else min(abs(i-j),4-abs(i-j))*10
            rows.append(dict(mode=modes,cam_A_ms=10*i,cam_B_ms=10*j,min_gap_ms=gap,
                worst_A_ms=max(a),worst_B_ms=max(b),both_fresh=sum(max(x,y)<=30 for x,y in zip(a,b)),slots=4))
    f=pd.DataFrame(rows)
    assert len(f)==16
    assert f.query("mode=='single' and min_gap_ms==20").both_fresh.max()==3
    assert len(f.query("mode=='single' and both_fresh==4"))==2
    assert len(f.query("mode=='common' and both_fresh==4"))==1
    return f
if __name__=='__main__':print(phases().to_string(index=False))
