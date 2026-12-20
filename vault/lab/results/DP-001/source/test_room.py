import numpy as np,itertools
from room import *
from common import norm
def test():
    sig={};g={}
    for dev in IDS:
        sig[dev],g[dev]=samples(dev,n=4)
        ref=samples(dev,n=1)[0]
        for key,q in ref.items():np.testing.assert_allclose(sig[dev][key][:,:1],q,atol=1e-12,rtol=0)
        print(dev,'maximum speed m/s',max(norm(g[dev]['v'])),'peak deg/s',np.degrees(max(norm(g[dev]['omega']))))
    sep=min(norm(g[A]['p']-g[B]['p']))
    assert sep>.396
    overlap=merged(g[A],g[B])
    print('Minimum centre separation',sep,'surface lower bound',sep-2*(.18+.018))
    print('Overlapping projections, 10 ms indices',np.flatnonzero(overlap))
    assert all(overlap[k] for k in (20,260,500,740))
    for dev,word in SYMBOL.items():
        for changes in itertools.product('01?',repeat=8):
            delta=sum(x!='?' and x!=y for x,y in zip(changes,word))
            if changes.count('?')<=3 and delta<=1:assert identify(''.join(changes))==dev
    for cfg in [Experiment(v,budget=v,mask='clear') for v in ('reserved','elastic','priority','enough')]:
        counts=Counter()
        for k in range(T):
            _,cost=batch(k,list(IDS),cfg,sig,overlap,None,[0]);counts+=cost
        counts=[(d,counts[d,'camera'],counts[d,'sweep'],counts[d,'range']) for d in IDS]
        print(cfg.budget,counts)
if __name__=='__main__':test()
