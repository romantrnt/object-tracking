from ink import *
from plates import csv,two,head
import numpy as np
def plate():
    fig,(a,b)=two(h=4.04)
    d=csv('transfer/preintegration')
    for mode,color,name in [('first',BAD,'First'),('mean',IMU,'Mean'),('midpoint',UWB,'Midpoint'),('rotate',LH,'Rotated')]:
        g=d[d.method==mode].iloc[1:]
        a.plot(g.t_ms/1000,g.tip_mm,label=name,color=color)
    head(a,'A.  Ideal inputs at 1 kHz')
    a.set_yscale('log')
    a.set(ylim=(.0001,5000),xlim=(0,6),xlabel='Time (s)',ylabel='Tip error at 100 Hz (mm)')
    a.set_yticks([.0001,.001,.01,.1,1,10,100,1000],['0.0001','0.001','0.01','0.1','1','10','100','1,000'])
    a.legend(loc='upper left',ncol=2,fontsize=10.5)
    v=csv('transfer/draws').pivot(index='draw',columns='mode',values='tip_mm')
    x=v.pixels_blackout.to_numpy()
    y=v.pixels_ranges.to_numpy()
    for mask,c,j in [((x<=20)&(y>20),BAD,'Pass lost'),((x>20)&(y<=20),LH,'Pass gained'),((x>20)==(y>20),IR,'Same outcome')]:
        b.scatter(x[mask],y[mask],color=c,s=32,zorder=5,label=j)
    b.axhline(20,color=MUTED,ls='--',lw=1);b.axvline(20,color=MUTED,ls='--',lw=1)
    b.plot([0,70],[0,70],color=RULE,lw=1.4)
    head(b,'B.  Optical loss with noisy inputs')
    b.set(xlim=(0,max(100,x.max()+5)),ylim=(0,max(83,y.max()+10)),xlabel='Coast, peak tip error (mm)',ylabel='Radio, peak tip error (mm)')
    b.legend(loc='upper right',fontsize=10.7)
    save(fig,'rail-study')
if __name__=='__main__':plate()
