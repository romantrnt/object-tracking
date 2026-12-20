"""Unseen phases with a post-release scoring window. Same synthetic motion."""
from timing import solve,MS
from common import np,folder
import pandas as pd
def evaluate():
    sec=folder('timing')
    available=np.setdiff1d(np.arange(1000,8001,2),1000+246*np.arange(33))
    starts=np.sort(np.random.default_rng(4108).choice(available,64,replace=False))
    tests=[]
    for length in [1500,2000,2500,3000]:
        d=solve(np.full(len(starts),3),starts,length)
        for j,start in enumerate(starts):
            end=start+length
            idx=np.flatnonzero((MS>=end)&((d['received'][:,j]&3)!=0))[:6]
            for epoch,k in enumerate(idx,1):
                run=slice(k,k+51)
                assert (d['age_ms'][run,j]<=80).all()
                tests.append([length,start,epoch,MS[k]-end,d['tip_mm'][k,j],d['wall_mm'][k,j],
                    d['tip_mm'][run,j].max(),d['wall_mm'][run,j].max(),2*np.count_nonzero(d['age_ms'][:k,j]>80)+2*(k-idx[0])])
    f=pd.DataFrame(tests,columns='loss_ms start_ms epoch wait_ms tip_mm wall_mm peak100_mm wall100_mm held_ms'.split())
    assert len(f)==64*4*6
    f.to_csv(sec/'unseen_onsets.csv',index=False)
    results=f.assign(bad=f.peak100_mm>20,first_bad=f.tip_mm>20).groupby(['loss_ms','epoch']).agg(
        delay_max_ms=('wait_ms','max'),peak_mm=('peak100_mm','max'),wall_mm=('wall100_mm','max'),
        first_fail=('first_bad','sum'),any_fail=('bad','sum'),held_max_ms=('held_ms','max'))
    results.to_csv(sec/'unseen_policy.csv')
    print(results.round(2).to_string())
if __name__=='__main__':evaluate()
