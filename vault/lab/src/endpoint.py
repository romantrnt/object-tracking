"""Out-of-draw and out-of-speed tests of a one-sided quadratic endpoint fit."""
from plates import *
from common import norm,dump,TIP,hit,folder
from navigation import replay,standard
from synthetic import create
from sqrt_filter import rot_jac
from stroke import filter_points
def path(z,label):
    history=replay(z,standard('chain',label,200))[0]
    p,v,r,bg=[np.stack([s[i] for s in history]) for i in (0,1,2,4)]
    ahead=r@rot_jac((z.imu[...,3:]-bg)*.03)[0]
    now=hit(p+r@TIP,r[...,1])
    forecast=hit(p+.03*v+ahead@TIP,ahead[...,1])
    assert np.isfinite(forecast).all() and np.isfinite(now).all()
    return now,forecast
def weights(k,offset):
    x=np.arange(1-k,1,dtype=float)/k
    A=np.stack([x**i for i in range(3)],axis=1)
    w=np.array([1.,offset/k,(offset/k)**2])@np.linalg.pinv(A)
    np.testing.assert_allclose(w@A,[1.,offset/k,(offset/k)**2],atol=1e-12)
    return w
def smooth(f,k,offset=0):
    y=f.copy()
    y[k-1:]=np.lib.stride_tricks.sliding_window_view(f,k,axis=0)@weights(k,offset)
    return y
def measures(truth,f,ids):
    d=norm(f[ids]-truth[ids,None])*1000
    d2=norm(np.diff(f[ids],n=2,axis=0))*1000
    return [np.percentile(d,95,axis=0),d.max(axis=0),np.sqrt(np.mean(d2*d2,axis=0))]
def run():
    out=folder('output');rows=[];save_data={};winner=None
    for series,root,rate,mode in [('reference',6319,1.,'visible'),('faster',27860,1.35,'visible'),
                                   ('radio',6319,1.,'ranges'),('bias',6319,1.,'biased')]:
        gold,z=create('chain',n=32,root=root,rate=rate)
        truth=hit(gold.p+gold.r@TIP,gold.r[...,1])[4:424]
        assert np.isfinite(truth).all()
        now,forecast=path(z,mode)
        if series=='reference':
            np.testing.assert_allclose(forecast[:,0],csv('chain/visible')[['forecast_m_u','forecast_m_v']],atol=2e-12,rtol=0)
        timing=np.arange(1,421)*.01
        region=slice(49,420) if mode=='visible' else slice(149,349)
        methods=[('hold',1,now),('predict',1,forecast)]
        if mode=='visible':
            pad=np.stack([filter_points(u/[10.,3.],timing,58)*[10.,3.] for u in forecast.transpose(1,0,2)],axis=1)
            methods.append(('pad',1,pad))
        for k in [5,7,9,11,13,15,17,21]:
            methods.extend([('smooth',k,smooth(forecast,k)),('extrapolate',k,smooth(now,k,3))])
        stats={}
        for key,k,test in methods:
            p,peak,rms=measures(truth,test,region)
            stats[key,k]=(np.median(p[:16]),np.median(rms[:16]))
            for i in range(len(p)):
                split=('train' if i<16 else 'test') if series=='reference' else ('challenge' if series=='faster' else 'diagnostic')
                rows.append([series,split,root,rate,key,k,i,p[i],peak[i],rms[i]])
        if series=='reference':
            limit=stats['predict',1][0]
            subset=[(key,k) for key,k in stats if key in ('predict','smooth','extrapolate') and stats[key,k][0]<=limit+1.e-9]
            winner=min(subset,key=lambda pair:stats[pair][1])
            print('Training P95 ceiling',limit,'qualified',subset,'selected',winner)
        best=next(h for key,k,h in methods if (key,k)==winner)
        save_data.update({series+'_chosen':best,series+'_truth':truth,series+'_predict':forecast})
    np.savez_compressed(out/'endpoint.npz',**save_data)
    table=pd.DataFrame(rows,columns='series split root speed method samples draw p95_mm peak_mm rms_d2_mm'.split())
    table.to_csv(out/'endpoint.csv',index=False)
    summary=table.groupby(['series','split','method','samples'])[['p95_mm','peak_mm','rms_d2_mm']].median().reset_index()
    summary.to_csv(out/'endpoint-summary.csv',index=False)
    keep=summary[(summary.method.isin(['predict','pad']))|((summary.method==winner[0])&(summary.samples==winner[1]))]
    print(keep.round(4).to_string(index=False))
    checks=[]
    for (series,split),v in table.groupby(['series','split']):
        x=v[v.method=='predict'].sort_values('draw')
        y=v[(v.method==winner[0])&(v.samples==winner[1])].sort_values('draw')
        checks.append(dict(series=series,split=split,p95_better=sum(y.p95_mm.values<x.p95_mm.values),
          smoother=sum(y.rms_d2_mm.values<x.rms_d2_mm.values),size=len(x)))
    dump(out/'choice.json',dict(rule='Lowest training median RMS second difference subject to no larger training median P95 than the unsmoothed prediction. Exclude the display pad and hold from selection.',
            selected=winner,weights=weights(winner[1],3 if winner[0]=='extrapolate' else 0) if winner[1]>1 else [1],
            training_limit_mm=limit,comparisons=checks,score='Visible studies from 500 through 4200 ms. Radio and bias score only 1500 through 3490 ms, irrespective of permission to draw.'))
    print(checks)
    fig,(a,b)=two(h=3.95)
    for ax,split,title in [(a,'test','A.  Reserved draws'),(b,'challenge','B.  Motion at 1.35 × speed')]:
        head(ax,title)
        s=summary[summary.split==split]
        for key,c,label in [('smooth',IR,'Filter predictions'),('extrapolate',UWB,'Fit past hits')]:
            u=s[s.method==key]
            ax.plot(u.samples,u.p95_mm,ls='-',color=c,label=label,marker='o',ms=4)
        ax.axhline(s[s.method=='predict'].p95_mm.iloc[0],ls='--',color=MUTED,label='Predict')
        ax.axvline(winner[1],ls=':',color=IMU,lw=1.,ymin=0,ymax=.79)
        ax.set(yscale='linear',xticks=[5,9,13,17,21],xlabel='Samples in the causal fit',ylabel='Median P95 error (mm)')
        ax.legend(loc='upper center',fontsize=9.8,ncol=2,columnspacing=.7,handlelength=1.6)
        ax.set_ylim(9,24 if split=='test' else 43)
    save(fig,'endpoint')
if __name__=='__main__':run()
