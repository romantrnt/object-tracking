from chip import *
def test_strict_duplicates():
    x=pd.DataFrame(dict(local_timestamp=np.arange(1,11),rssi=4,data='x'))
    keep,cut,suffix,rep=dedup(pd.concat([x,x,x[:4]]))
    assert cut==10 and suffix and rep and keep.sum()==10
    y=x.copy()
    y.loc[9,'rssi']=5
    keep,cut,suffix,rep=dedup(pd.concat([x,y]))
    assert keep.sum()==11 and not suffix and not rep
    assert not dedup(x)[-1]
