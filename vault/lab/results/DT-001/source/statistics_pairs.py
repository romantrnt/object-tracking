"""Matched comparisons. One independent noise draw is the unit, never a 10 ms tick."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
SEED=220945
def paired(peak,ref,rng):
    z=np.column_stack((peak,ref))
    index=rng.integers(len(z),size=(5000,len(z)))
    diff=z[:,0]-z[:,1]
    lower,upper=np.quantile(np.median(diff[index],axis=1),[.025,.975])
    return dict(n=len(diff),median_mm=np.median(peak),worst_mm=np.max(peak),
        paired_change_mm=np.median(diff),lower_mm=lower,upper_mm=upper,
        improves=(diff<0).sum(),passes=(z[:,0]<=20).sum())
def analyse(main,cross,out):
    rng=np.random.default_rng(SEED)
    a=pd.read_csv(main/'per-draw.csv');x=pd.read_csv(cross/'per-draw.csv')
    b=pd.read_csv(main/'recovery.csv')
    rec=[];diags=[]
    for label,df in [('DP',a),('DC',x)]:
        for (k,d),q in df.groupby(['plan','device_id']):
            if len(q)==1:continue
            row=dict(batch=label,plan=k,device_id=d,n=len(q),**{t:q[t].sum() for t in
             ['present','current','predicted','unavailable','issued','wrong_issued','wrong_current','tip_bad','centre_bad']})
            for name in ('tip_mm','centre_mm','angle_deg','axis_deg','wall_mm'):
                z=q['issued_max_'+name]
                row[f'median_peak_{name}']=z.median()
                row[f'max_{name}']=z.max()
            row['draws_wrong']=(q.wrong_issued>0).sum()
            row['draws_bad_tip']=(q.tip_bad>0).sum()
            diag=q.gap_max_tip_mm
            row['draws_complete_gap']=int((q.gap_evaluable==200).sum())
            row['diagnostic_median_mm']=diag.median()
            row['diagnostic_max_mm']=diag.max()
            rec.append(row)
    for device,allcase in a.groupby('device_id'):
        m=allcase.pivot(index='draw',columns='plan',values='gap_max_tip_mm')
        assert len(m)==32
        for key in ['mixed-enough','mixed-common','mixed-bias','mixed-bias_open','mixed-off']:
            diags.append(dict(plan=key,device_id=device,**paired(m[key].values,m['mixed-off'].values,rng)))
        for label in ('one','two','cir'):
            group=m[[f'transfer-{label}-{i}' for i in range(8)]]
            row=dict(plan='transfer-'+label,device_id=device,**paired(group.median(axis=1).values,m['mixed-off'].values,rng))
            row.update(min_window=group.median().min(),max_window=group.median().max(),worst_any_mm=group.values.max())
            diags.append(row)
    returns=[]
    for (case,d,visit,first),g in b.groupby(['plan','device_id','visit','start_ms']):
        row=dict(plan=case,device_id=d,visit=visit,return_ms=first,n=len(g),duration_ms=g.duration_ms.iloc[0])
        for key in ['first_current_ms','first_good_ms','five_confirmed_ms']:
            z=g[key].dropna()
            row[key+'_missing']=len(g)-len(z)
            row[key+'_p50']=np.median(z) if len(z) else np.nan
            row[key+'_p95']=np.quantile(z,.95,method='inverted_cdf') if len(z) else np.nan
        row['later_wrong']=g.later_bad.sum()
        row['draws_later_wrong']=int(sum(g.later_bad>0))
        returns.append(row)
    for name,rows in [('limits',rec),('ablation',diags),('return-time',returns)]:
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
    print('Paired per-device groups',len(rec),len(diags),len(returns))
if __name__=='__main__':
    a,c,b=map(Path,sys.argv[1:])
    b.mkdir(exist_ok=False,parents=True)
    analyse(a,c,b)
    (b/'config.json').write_text(json.dumps(dict(dp=a.name,dc=c.name,seed=SEED,n=5000,
       statistic='Median within-draw difference. Schedule transfer first takes the median over eight windows per draw. No resampling of ticks or of windows.'),indent=2))
