from ink import *
import pandas as pd
import numpy as np
from timing import solve,MS

def main():
    out=folder('timing')
    a=pd.read_csv(out/'unseen_onsets.csv')
    case=a[(a.loss_ms==2500)&(a.epoch==3)].nlargest(1,'peak100_mm').iloc[0]
    start=int(case.start_ms); end=start+2500
    d=solve([3],start,2500)
    trace=pd.DataFrame({'ms':MS,'since_end_ms':MS-end,'tip_mm':d['tip_mm'][:,0],'wall_mm':d['wall_mm'][:,0],
        'arrivals':d['received'][:,0],'age_ms':d['age_ms'][:,0]})
    cut=trace[(trace.since_end_ms>=-10)&(trace.since_end_ms<=200)]
    cut.to_csv(out/'counterexample.csv',index=False)
    pub=cut[(cut.since_end_ms>=case.wait_ms)&(cut.since_end_ms<=case.wait_ms+100)]
    peak=pub.loc[pub.tip_mm.idxmax()]
    assert abs(pub.tip_mm.max()-case.peak100_mm)<1e-7
    print(start,end,case.wait_ms,peak.to_dict())
    fig,(ax,b)=plt.subplots(1,2,figsize=(10.5,3.85),width_ratios=[1.2,1],layout='constrained')
    for j,(ys,c) in enumerate([('tip_mm',IR),('wall_mm',IMU)]):
        ax.plot(cut.since_end_ms,cut[ys],color=c,label=['Tip','Wall'][j])
    ax.axvspan(case.wait_ms,case.wait_ms+100,zorder=-2,color=TINT)
    ax.axhline(20,color=BAD,ls='--',lw=1.2)
    ax.scatter([case.wait_ms,peak.since_end_ms],[case.tip_mm,peak.tip_mm],color=[IR,BAD],s=43,zorder=5)
    ax.annotate(f'{case.tip_mm:.1f}',(case.wait_ms,case.tip_mm),xytext=(32,-33),textcoords='offset points',color=IR,fontsize=12)
    ax.annotate(f'{peak.tip_mm:.1f} mm',(peak.since_end_ms,peak.tip_mm),xytext=(7,7),textcoords='offset points',fontsize=12,color=BAD)
    ax.set(xlim=(10,155),ylim=(0,48),xlabel='Time since optical return (ms)',ylabel='Error (mm)')
    ax.set_title('A.  Third delivery at +20 ms',loc='left')
    ax.legend(loc='upper right',ncol=2)
    b.set_title('B.  For the next 100 ms',loc='left')
    f=a[a.epoch==3].groupby('loss_ms')
    x=np.arange(4)
    for i,(y,c,name) in enumerate([('tip_mm',IR,'At release'),('peak100_mm',BAD,'Any breach')]):
        counts=f[y].apply(lambda z:(z>20).sum()).to_numpy()
        b.bar(x+(i-.5)*.36,counts,width=.34,color=c,label=name)
        for p,v in zip(x+(i-.5)*.36,counts):
            b.text(p,v+1,str(v),ha='center',va='bottom',color=c,fontsize=12)
    b.set(xticks=x,xticklabels=['1.5','2.0','2.5','3.0'],yticks=[0,16,32,48,64],ylim=(0,78),xlabel='Optical loss (s)',ylabel='Tip failures / 64 onsets')
    b.legend(loc='upper left')
    save(fig,'return-test')
if __name__=='__main__':main()
