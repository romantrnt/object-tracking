from return_cue import *
def test_defer():
    age=[100010,100020,20,40,80,90,100,20,30,90,40]
    z=after_return(age)
    assert (z[:7]>=100000).all()
    assert z[7:].tolist()==[0,10,20,0]
    for k in range(1,len(age)):
        assert (after_return(age[:k])==z[:k]).all()
