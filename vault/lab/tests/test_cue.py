from cue import *
def test_stale_out_of_order():
    assert ages([(3,2,2,'i'),(4,4,4,'u'),(5,4,4,'l'),(6,2,2,'i')],6).tolist()==[100010,100020,10,20,10,20]
    t=np.array([1490,1500,3490,3500,3510])
    assert loss(t,1500,3500).tolist()==[0,1,1,0,0]
    assert loss(t,1500,3500,10).tolist()==[0,0,1,1,0]
    assert pure([0,1,0,1,1,1])==3
def test_cue_subsets():
    g=select(np.array([20,40,80,90]),np.array([[19,30],[19,19],[20,20],[1,1]]),np.array([0,1,0,0],bool))
    assert g['fresh80'].sum()==5 and g['fresh80_hint'].sum()==3
    assert not (g['fresh80_hint']&~g['fresh80']).any()
