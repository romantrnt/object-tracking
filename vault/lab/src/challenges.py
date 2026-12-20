"""Synthetic interventions. Access to truth is intentional and restricted to diagnosis."""
import numpy as np
import pandas as pd
from common import NODES,RUN,folder,unit,norm,mv,skew,dump
from geometry import sensitivity,information,itertools
from timing import solve,MS

def challenge():
    out=folder('timing')
    seen=pd.read_csv(out/'unseen_onsets.csv')
    test=seen[(seen.loss_ms==2500)&(seen.epoch==3)]
    start=test.start_ms.to_numpy()
    epoch=start+2500+test.wait_ms.to_numpy()
    rows=[]
    for tag in ['unchanged','position','velocity','both']:
        d=solve(np.full(len(start),3),start,2500,reset=tag,when=epoch)
        for j,ms in enumerate(epoch):
            interval=slice(ms//2,ms//2+51)
            error=d['tip_mm'][interval,j]
            rows.append([tag,start[j],ms,error[0],error.max(),d['wall_mm'][interval,j].max(),norm(d['velocity_error'][ms//2,j])])
    table=pd.DataFrame(rows,columns='intervention start_ms restart_ms tip_mm peak100_mm wall100_mm speed_error_mps'.split())
    np.testing.assert_allclose(table.peak100_mm[:64],test.peak100_mm,rtol=0,atol=1e-10)
    table.to_csv(out/'oracle_intervention.csv',index=False)
    print(table.assign(failed=table.peak100_mm>20).groupby('intervention').agg(fail=('failed','sum'),worst=('peak100_mm','max'),median=('peak100_mm','median')))
    print(table[table.start_ms==4322].to_string(index=False))

def balanced():
    out=folder('geometry')
    raw=np.load(out/'rays.npz')
    p=raw['truth_m']; prior=raw['prior_m']
    train=((np.floor(p[:,0]/1.25)+np.floor(p[:,1]/1.25)).astype(int)%2==0)
    expected,_=information(p[:192][train[:192]])
    candidates=[(float(np.quantile(sensitivity(expected[:,ix].sum(1)),.95)),ix) for ix in itertools.combinations(range(9),4)]
    # Geometry-equivalent symmetric layouts tie within numerical precision.
    chosen=min(candidates,key=lambda v:(round(v[0],9),v[1]))[1]
    ids=np.array(chosen)
    a=skew(raw['bearing'][:,ids])/norm(prior[:,None]-NODES[ids])[...,None,None]
    b=mv(a,NODES[ids]).reshape(-1,12)
    est=mv(np.linalg.pinv(a.reshape(-1,12,3)),b)
    result={'train_points':int(train[:192].sum()),'ids':ids+1,'rule':'checkerboard on 8x8 XY cells, three heights, P95 bound tie at 9 decimals then index order'}
    for name,fit in [('balanced',est),('west_only',raw['trained']),('upper',raw['top']),('pick',raw['pick']),('all',raw['all'])]:
        err=norm(fit-p)*1000
        result[name]={'train_p95_mm':np.percentile(err[train],95),'test_p95_mm':np.percentile(err[~train],95),'test_max_mm':err[~train].max(),'test_over20':int((err[~train]>20).sum())}
    dump(out/'balanced.json',result)
    print(result)
if __name__=='__main__':balanced();challenge()
