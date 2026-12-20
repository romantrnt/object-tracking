"""Check the public calculations against independent, instrumented experiments.
The pinned original remains the reference for previous chapters.
"""
from common import *
import pandas as pd
import subprocess
docs=ROOT/'published'/'docs'
def verify():
    local=lambda k:pd.read_csv(RUN/(k+'.csv'))
    pub=lambda k:pd.read_csv(docs/(k+'.csv'))
    results={}
    def check(name,a,b,tol=1e-5):
        x,y=np.asarray(a,float),np.asarray(b,float)
        assert x.shape==y.shape
        np.testing.assert_allclose(x,y,atol=tol,rtol=0,equal_nan=True)
        results[name]=dict(count=int(np.isfinite(x).sum()),max_delta=float(np.nanmax(abs(x-y))),limit=tol)
    pd.set_option('display.max_columns',50)
    a=local('pnp/leverage-summary')
    b=pub('sight')
    maps=dict(zip(['repeat2','repeat3','repeat6','vertical','diagonal','across','grip2','grip4'],list(b.views.unique())))
    a['views']=a.layout.map(maps)
    a['model']=a.cal.map(dict(exact='ideal',fitted='fitted',shifted='shift'))
    a=a.set_index(['views','model']).loc[list(zip(b.views,b.model))]
    check('image reports',a[['solved','bad20','wall50','kept','kept_bad20']],b[['frames','bad','wall50','kept','kept_bad']],0)
    check('camera and rail',a[['tip95_mm','peak_mm','wall95_mm','pixel95','bound95_mm']],b[['tip95','peak','wall95','rms95','spread95']],1.e-3)
    a=local('diversity/pose-trials').set_index(['case','draw'])
    b=pub('budget-trials').set_index(['case','draw']).loc[a.index]
    assert len(b)==640
    check('Joseph vs square root',a[['tip_peak_mm','center_peak_mm','angle_peak_deg','wall_peak_mm','end_nees','mean_nis_per_dof']],
        b[['peak_tip_mm','peak_centre_mm','peak_angle_deg','peak_wall_mm','end_nees','mean_nis_per_dof']],1e-6)
    a=local('opaque/controls')
    b=pub('dependence')
    a['case']=a['case'].replace({'independent':'iid'})
    a=a.set_index(['case','n_reports','method']).loc[list(zip(b['case'],b.n,b.method))]
    check('dependence',a[['actual_axis_std_mm','within_95','mean_nees','p95_mm']],b[['actual_mm','empirical','nees','root_q95_squared_mm']],2e-8)
    delta=b.root_q95_squared_mm-b.p95_mm
    print('P95 on distances versus root of interpolated squared distances',delta.min(),delta.max())
    assert delta.min() >= -1e-8 and delta.max()<.00001
    z=local('vive/radius')
    for data,tag in zip(get(docs/'returns.json'),['fixed-tip','8']):
        check('radii '+tag,z[z.fig==tag].r_mm,[x['radius'] for x in data['bounds']],1e-6)
    z=get(docs/'boundaries.json')
    from opaque import examples,decide
    from dataclasses import replace
    poses={p.case:p for p in examples()}
    checks=[]
    for row in z['policy']:
        p=replace(poses[row['case']],draw_ms=row['decision_ms'],request_ms=row['requested_ms'])
        checks.append([int(decide(p)['independent_update']),row['independent_update']])
    check('ingestion rule',*np.asarray(checks).T,0)
    r=local('clusters/masking')
    for prior,key in [(0,'centred'),(420,'drifted')]:
        g=next(k for k in z['gates'] if k['prior']==prior and k['gate']==3)
        m=r[(r['method']=='hard')&(r.start==key)]
        check('sequential range residuals '+key,np.sqrt(m.scalar_nis),abs(np.array(g['nodes'])[:,0]),1e-6)
        check('sequential pose '+key,m.posterior_mm.iloc[0],g['after_mm'],1e-7)
    t=local('ambiguity/paths').iloc[-1]
    check('opposite walls',[2*t.wall_xz_m_half_mm,2*t.tip_m_half_mm],[z['twin']['wall_mm'],z['twin']['tip_mm']],1e-6)
    spin=local('axis/roll').query('incidence_deg==0').rename(columns={'tip_offset_mm':'offset_mm','axis_tilt_deg':'tilt_deg'})
    axes=pub('axial')
    merged=axes.merge(spin,on=['depth_m','roll_deg','offset_mm','tilt_deg'],validate='one_to_one')
    assert len(axes)==len(merged)==730
    check('axial rotation',merged[['tip_mm_x','wall_mm_x','direction_deg']],merged[['tip_mm_y','wall_mm_y','beam_deg']],1.e-6)
    b=pub('bridge-trials').set_index(['case','draw'])
    assert b.index.is_unique and len(b)==1280
    a=local('block/trials').set_index(['case','draw'])
    kept=b.loc[b.index.isin(a.index)]
    assert len(kept)==17*64
    check('moving frame 15',a.loc[kept.index,['peak_centre_mm','peak_tip_mm','peak_angle_deg','peak_direction_deg',
        'peak_wall_mm','end_bias_dps','rate_rms_dps','end_nees']],kept,1e-6)
    f=local('block/coast-trials').set_index(['case','draw'])
    extra=b.loc[~b.index.isin(a.index)]
    check('moving frame 21',f.loc[extra.index,['peak_tip_mm','peak_angle_deg','peak_direction_deg','peak_wall_mm','end_bias_dps','nees']],
        extra[['tip_mm','angle_deg','direction_deg','wall_mm','bias_dps','nees']],1e-6)
    print(pd.DataFrame(results).T)
    dump(folder('comparison')/'new-chapters.json',dict(results=results,
        inputs={p.name:sha(p) for p in [docs/(n+'.'+ext) for ext in ['csv','json'] for n in (['sight','returns','axial','budgets','budget-trials','dependence','bridge-trials','bridge'] if ext=='csv' else ['returns','boundaries','bridge'])]}))
if __name__=='__main__':verify()
