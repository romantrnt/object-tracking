"""Link the web marker-cover experiment to a real pose estimator on saved synthetic pixels."""
from plates import *
from camera import fixtures,triangulate,rigid
from pixels import lens_models
from common import norm,hit,TIP,folder
def run():
    out=folder('abi')
    g=csv('abi/grips')
    d=array('camera/centroids')
    t,p,r,ax,l,lights,los=fixtures()
    x,good=triangulate(d['uv_px'],d['visible'],lens_models())
    truth=p+r@TIP
    w=hit(truth,r[...,1])
    samples={};records=[]
    for row in g.itertuples():
        if row.mask not in samples:
            keep=good&((row.mask&(1<<np.arange(8)))>0)
            c,U,_,valid=rigid(x,keep,l)
            tip=c+U@TIP;wall=hit(tip,U[...,1])
            e=np.where(valid,1000*norm(tip-truth),np.nan)
            f=np.where(valid,1000*norm(wall-w),np.nan)
            samples[row.mask]=np.stack([keep.sum(-1),valid,e,f])
        n,ok,e,f=samples[row.mask]
        records.append([int(ok.sum()),int(np.isfinite(f).sum()),np.nanpercentile(e,95) if np.isfinite(e).any() else np.nan,
            np.nanpercentile(f,95) if np.isfinite(f).any() else np.nan,int((e<=20).sum()),int((f<=20).sum())])
    g[['pose','wall','p95_tip_mm','p95_wall_mm','tip_20','wall_20']]=np.array(records)
    for key in ['pose','wall','tip_20','wall_20']:g[key]=g[key].astype(int)
    assert (g.query('free<3').pose==0).all()
    np.savez_compressed(out/'grip-trace.npz',time_s=t,masks=list(samples),usable_and_residuals=np.stack(list(samples.values())))
    g.to_csv(out/'grip-results.csv',index=False)
    for n,df in g.groupby('installed'):
        print(n,'free',df.free.min(),df.free.max(),'of 65 positions with >=3',sum(df.free>=3),'always',sum(df.pose==len(t)),
          'sometimes',sum((df.pose>0)&(df.pose<len(t))),'never',sum(df.pose==0))
        print('Paired exposures',len(df)*len(t),'usable',df.pose.sum(),'below limits',df.tip_20.sum(),df.wall_20.sum())
        print(df.loc[df.p95_wall_mm.idxmax()].to_dict() if df.p95_wall_mm.notna().any() else 'No data')
    fig,(a,b)=two(h=3.95)
    head(a,'A.  Uncovered emitters')
    head(b,'B.  A pose and a useful hit')
    for k,c in [(4,IMU),(8,IR)]:
        sub=g[g.installed==k]
        a.step(sub.center_pct,sub.free,where='mid',label=f'{k} installed',color=c)
        b.step(sub.center_pct,sub.pose*100/len(t),where='mid',color=c,label=f'{k} LEDs · pose')
        b.step(sub.center_pct,sub.wall_20*100/len(t),where='mid',color=c,ls='--',lw=1.3,label=f'{k} LEDs · hit ≤20 mm')
    for ax in (a,b):ax.set(xlim=(17,83),xticks=[18,30,40,50,60,70,82],xlabel='Grip centre (% of length)')
    a.set(ylim=(0,7.1),yticks=range(0,8),ylabel='Emitter count')
    a.axhline(3,color=BAD,ls=':',lw=1.1)
    a.legend(loc='upper center',ncol=2,columnspacing=1,fontsize=10.5)
    b.set(ylim=(-4,126),yticks=[0,25,50,75,100],ylabel='Frames retained (%)')
    b.legend(loc='upper center',fontsize=9.8,ncol=2,columnspacing=1,handlelength=1.6)
    save(fig,'grip')
if __name__=='__main__':run()
