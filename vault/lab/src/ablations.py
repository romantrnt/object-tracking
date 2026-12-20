"""Paired extensions on fresh streams. The motion is unchanged."""
from dataclasses import asdict,replace
import numpy as np
import pandas as pd
from common import dump,folder
from navigation import standard,bootstrap,score
from synthetic import create

def run():
    base=standard('chain','ranges')
    visible=standard('chain','visible')
    a=[base,standard('chain','inertial'),visible,replace(visible,mode='shared_30mm',common_pose=.03),
       *[replace(base,mode='receipt_'+tag,at_receipt=tag) for tag in ('u','i','l','il','ilu')],
       replace(base,mode='upper4',anchors=(0,1,2,3)),
       replace(base,mode='two_levels4',anchors=(0,2,5,7)),
       replace(base,mode='miss_third',reject_mod=3),
       replace(base,mode='reverse_order',anchors=tuple(range(8,-1,-1))),
       replace(base,mode='lag_150ms',extra_delay=10),
       replace(base,mode='jitter',jitter_seed=2477),
       replace(base,mode='jitter_receipt',jitter_seed=2477,at_receipt='ilu')]
    for mm in [0,30,60,90,120,150,180,210,240,300,375,450]:
        for strategy in ['plain','gate','cauchy']:
            a.append(replace(base,mode=f'{strategy}_{mm:03d}',bias=mm/1000,hard=strategy=='gate',cauchy=strategy=='cauchy'))
    out=folder('extensions')
    root=910244
    truth,sensors=create('chain',n=64,root=root)
    dump(out/'design.json',dict(root=root,draws=64,conditions=[asdict(m) for m in a]))
    results=[]; trials=[]; by_mode={}
    for cfg in a:
        stat=score(truth,sensors,cfg)
        row=stat['summary']
        peaks=stat['by_seed'].tip_mm.to_numpy()
        by_mode[cfg.mode]=peaks
        trials.append(stat['by_seed'].assign(mode=cfg.mode))
        results.append(dict(**row,bias_mm=cfg.bias*1000,**bootstrap(peaks,by_mode['ranges'])))
        print(cfg.mode,round(row['median_peak_mm'],3),row['pass_count'],round(row['mean_nees'],2),flush=True)
    np.testing.assert_allclose(by_mode['ranges'],by_mode['plain_000'],rtol=0,atol=1e-10)
    result=pd.DataFrame(results)
    result.to_csv(out/'summary.csv',index=False)
    pd.concat(trials).to_csv(out/'trials.csv',index=False)
    rows=[]
    for name in by_mode:
        if name.startswith('gate_') or name.startswith('cauchy_'):
            control='plain_'+name.split('_')[-1]
            rows.append(dict(treatment=name,control=control,**bootstrap(by_mode[name],by_mode[control])))
    pd.DataFrame(rows).to_csv(out/'vs_plain.csv',index=False)
if __name__=='__main__':run()
