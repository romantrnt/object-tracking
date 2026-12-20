"""Independent nonlinear fit on every nonconvergent, locally full-rank position."""
from scipy.optimize import least_squares
import numpy as np,pandas as pd
from common import RUN,NODES,folder,norm,unit
from scalar import PLANS,CONDITIONS
def run():
    out=folder('diversity')
    d=np.load(out/'scalar-input.npz')
    X=np.load(out/'scalar-fit.npz')
    rows=[]
    # All two-bearing and three-bearing failures lose geometric rank. The identical six-range 
    # open/screen case is evaluated once because its entire observation vector is identical.
    for case,name in [('open','six_ranges'),('shadow','six_ranges'),('screen','hybrid'),('shadow','hybrid'),('finer','hybrid')]:
        mask,sd,bias=CONDITIONS[case]
        o,r=PLANS[name]
        prior=d['prior'];truth=d['truth']
        clear=d['screen_clear']
        ranges=d['true_range']+sd*d['standard_range_noise']+bias*~clear
        bearing=d['bearing']
        for i in np.flatnonzero(np.isnan(X[case+'_'+name][:,0])):
            cams=[j for j in o if not mask or clear[i,j]]
            def residual(x):
                b=np.cross(unit(x-NODES[cams]),bearing[i,cams])/.001
                return np.r_[b.ravel(),(norm(x-NODES[r])-ranges[i,r])/sd]
            fit=least_squares(residual,prior[i],method='trf',xtol=1.e-11,ftol=1.e-11,gtol=1.e-11,max_nfev=300)
            x=fit.x
            positive=x-NODES[cams]
            valid=fit.success and ((positive*bearing[i,cams]).sum(1)>0).all()
            rows.append([case,name,i,int(fit.status),fit.nfev,fit.cost,valid,1000*norm(x-truth[i]),*x])
    table=pd.DataFrame(rows,columns='case layout index status n_eval cost valid error_mm x_m y_m z_m'.split())
    table.to_csv(out/'independent-fit.csv',index=False)
    stats=table.assign(pass_20=table.valid&(table.error_mm<=20)).groupby(['case','layout']).agg(
        previous_failures=('valid','size'),solved=('valid','sum'),pass_20=('pass_20','sum'),median_mm=('error_mm','median'),max_calls=('n_eval','max'))
    print(stats.round(3).to_string())
    stats.to_csv(out/'recovered.csv')
if __name__=='__main__':run()
