from ink import *
from plates import csv,two,head
import numpy as np
def lever():
    d=csv('calibration/pivot-trials')
    fig,(a,b)=two(h=3.92)
    for i,(label,color) in enumerate([('yaw',BAD),('narrow',UWB),('cradle',LH)]):
        block=d[d['case']==label]
        for ax,name in [(a,'residual_mm'),(b,'held_p95_mm')]:
            e=block[name]
            x=i+.19*np.sin(np.arange(len(e))*2.4)
            ax.scatter(x,e,s=11,color=color,alpha=.53,edgecolors='none')
            ax.plot([i-.28,i+.28],[e.median()]*2,color=INK,lw=1.9)
    for ax in a,b:ax.set(xticks=[0,1,2],xticklabels=['Yaw only','Narrow','Full cradle'],xlim=(-.5,2.5))
    head(a,'A.  Residual during calibration')
    head(b,'B.  Different test orientations')
    a.set(ylabel='Training RMS (mm)',ylim=(.65,.89))
    b.set_yscale('log')
    b.set(ylim=(.005,100),ylabel='P95 pivot error (mm)')
    b.set_yticks([.01,.1,1,10,100],['0.01','0.1','1','10','100'])
    save(fig,'pivot-fit')
def timebase():
    d=csv('calibration/clock')
    fig,(a,b)=two(h=3.9)
    head(a,'A.  Fit for 120 s, then test')
    head(b,'B.  An extra 90 ppm after training')
    t=d.truth_s
    for ax,keys in [(a,[('raw','Raw device',MUTED),('receipt','Fit arrivals',BAD),('offset','Offset only',UWB),('pulse','Affine pulses',IR)]),(b,[('drift_change','Frozen fit',BAD),('recent','Last 8 pulses',LH)])]:
        for key,name,col in keys:
            y=(d[key+'_s']-t)*1000
            ax.plot(t[::14],y[::14],color=col,lw=1.35,label=name)
        ax.set(xlabel='Reference time (s)',ylabel='Time error (ms)')
    a.axvspan(0,120,color=TINT,zorder=-3)
    a.set(xlim=(0,180),ylim=(-7,38),xticks=[0,30,60,90,120,150,180])
    a.legend(ncol=2,loc='upper left',fontsize=10.6)
    b.set(xlim=(120,180),ylim=(-.4,6.4))
    b.legend(loc='upper left')
    save(fig,'device-time')
if __name__=='__main__':lever();timebase()
