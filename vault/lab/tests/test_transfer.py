from trial_transfer import *
import itertools
def test_out_of_group():
    d=pd.DataFrame(itertools.product(range(1,5),range(1,9),range(1,11)),columns=['site','person','trial'])
    h={}
    for k,f,a,b in folds(d):
        assert not (a&b).any()
        if k=='joint':
            assert a.sum()==210 and b.sum()==10
            assert set(d.site[a]).isdisjoint(d.site[b]) and set(d.person[a]).isdisjoint(d.person[b])
        h[k]=h.get(k,0)+b.astype(int)
    assert len(h)==4 and all((v==1).all() for v in h.values())
