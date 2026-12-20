"""Does an optical shift and cross-axis covariance learned offline improve held-out navigation?"""
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from dataclasses import replace
from common import folder,dump,tr
from navigation import standard,score
from synthetic import Sensors,Truth
from sqrt_filter import log3
def run():
    out=folder('transfer')
    a=np.load(out/'rig-sensors.npz')
    z=Sensors(**{k:a[k] for k in Sensors.__annotations__})
    gt=Truth(**dict(np.load(out/'rig-truth.npz')))
    gold=np.load(out/'centroid-poses.npz')
    train=np.column_stack([gold['fit_pos_error_m'],gold['fit_angle_error_rad']])
    mean=train.mean(0)
    L=np.linalg.cholesky(np.cov(train.T))
    diag=np.diag(np.sqrt(np.mean(train**2,axis=0)))
    learn=np.diag(np.std(train,axis=0,ddof=1))
    corr=np.corrcoef(train.T)
    ir=gold['poses']
    center=ir.copy()
    center[...,:3]-=mean[:3]
    q=Rotation.from_quat(ir[...,3:].reshape(-1,4))
    center[...,3:]=(q*Rotation.from_rotvec(-mean[3:])).as_quat().reshape(ir[...,3:].shape)
    err=log3(tr(gt.r[:421,None])@q.as_matrix().reshape(*ir.shape[:2],3,3))
    diff=np.concatenate([ir[...,:3]-gt.p[:421,None],err],axis=-1)
    dump(out/'correlation.json',dict(train_mean=mean,train_correlation=corr,train_factor=L,
        test_mean=diff.mean((0,1)),test_correlation=np.corrcoef(diff.reshape(-1,6).T),
        dims='room xyz [m], local right xyz [rad]. Held-out statistics are diagnostics only.',
        note='All fitted parameters are computed only from 180 separate training poses in [4.21,6.00]s.'))
    modes=[('axis_rms',ir,diag),('mean_diag',center,learn),('mean_full',center,L)]
    reports=[];draws=[]
    old=pd.read_csv(out/'draws.csv')
    for base in ['visible','ranges']:
        for name,obs,noise in modes:
            plan=replace(standard('chain',base),ir_factor=tuple(map(tuple,noise)))
            data=score(gt,replace(z,ir=obs),plan)
            detail=data['by_seed']
            if name=='axis_rms':
                mode='pixels_tuned' if base=='visible' else 'pixels_ranges'
                expected=old[old['mode']==mode]
                np.testing.assert_allclose(detail.tip_mm,expected.tip_mm,atol=1e-8,rtol=0)
                np.testing.assert_allclose(detail.nees,expected.nees,atol=1e-7,rtol=0)
            draws.append(detail.assign(mode=base,weight=name))
            reports.append(dict(**data['summary'],weight=name))
    print('Training mean',mean,'test mean',diff.mean((0,1)))
    print('Training x/roll correlation',corr[0,4])
    table=pd.DataFrame(reports)
    table.to_csv(out/'weights.csv',index=False)
    pd.concat(draws).to_csv(out/'weights-draws.csv',index=False)
    print(table[['mode','weight','median_peak_mm','pass_count','mean_nees','median_angle_deg','predict_mm']].round(4).to_string(index=False))
if __name__=='__main__':run()
