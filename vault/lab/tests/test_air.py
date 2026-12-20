from air import *
def test_segments():
    assert longest([1,1,0,1,0])==2
    assert longest([1,1,0,1,0],list('ababc'))==1
    assert upper(np.arange(120))==118
    b=pd.DataFrame(dict(block=np.arange(10),width_s=1.,category=[0]*6+[1]*4,
                 available=[1,1,0,1,1,1,1,0,1,1],source=['e']*6+['w']*4)).astype({'available':bool})
    s,h=compare(b,np.array([1,1,1,1,0,0,1,1,0,1]),.5)
    assert (s['fp_starts'],s['missing'],s['longest_false_s'],s['missed_s'])==(2,2,2,2)
    assert s['recall']==2/3 and s['fpr']==3/5 and s['positive_per_slot']==.5
def test_independent_split():
    b=pd.DataFrame(dict(group='X',source='x',block=np.arange(100),width_s=1,available=True))
    a,z=split(b)
    assert a.block.max()==54 and z.block.min()==60 and set(a.index).isdisjoint(z.index)
