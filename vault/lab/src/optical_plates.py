from ink import *
import matplotlib as mpl
import numpy as np
import pandas as pd
from plates import array,csv,two,head
def centroids():
    d=array('camera/centroids')
    f=csv('camera/survey')
    fig,(a,b)=two(w=(1.15,1),h=4.15)
    j=int(np.argmin(np.abs(d['time_s']-2.0)))
    mask=d['visible'][j].T
    ax=np.arange(1,9)
    head(a,'A.  Rays retained at 2.00 s')
    a.set(xticks=ax,yticks=range(1,10),xticklabels=[str(i) for i in ax],yticklabels=['N'+str(i) for i in range(1,10)],xlim=(.5,8.5),ylim=(9.5,.5),xlabel='LED label')
    for i in range(9):
        for k in range(8):
            if not d['screen_clear'][j,k,i]:
                a.scatter(k+1,i+1,marker='x',s=32,color=BAD,lw=1)
            elif mask[i,k]:a.scatter(k+1,i+1,color=IR,s=50,zorder=5)
            else:a.scatter(k+1,i+1,facecolor='#ffffff',edgecolor=MUTED,lw=1,s=38,zorder=4)
    head(b,'B.  Reserved survey points')
    for i,y in enumerate(f.test_rms_px):
        b.plot([0,y],[i+1,i+1],color=IR,lw=1.4)
        b.scatter(y,i+1,s=37,color=IR,zorder=5)
        b.text(y+.012,i+1,f'{y:.3f}',fontsize=10,va='center')
    b.set(yticks=range(1,10),yticklabels=['N'+str(i) for i in range(1,10)],xlim=(0,.47),ylim=(9.5,.5),xlabel='Reprojection RMS (px)')
    save(fig,'centroids')
def leverage():
    df=csv('camera/direct')
    fig,(a,b)=two(h=3.97)
    for ax,field,title,end in [(a,'tip_p95_mm','A.  Working tip',5.7),(b,'wall_p95_mm','B.  Aim point on the wall',108)]:
        head(ax,title)
        for j,(key,label,c) in enumerate([('triangulate','Triangulate',MUTED),('pixels','Fit pixels',IR)]):
            y=df[df.method==key][field].to_numpy()
            x=np.arange(len(y))+.37*(j-.5)
            ax.bar(x,y,width=.34,color=c,label=label)
            for x1,v in zip(x,y):ax.text(x1,v+.024*end,f'{v:.2f}' if ax is a else f'{v:.1f}',ha='center',color=c,fontsize=11)
        ax.set(xticks=range(3),xticklabels=['Open','Screen','With grip'],ylabel='P95 error (mm)',ylim=(0,end))
        ax.legend(loc='upper left',ncol=2)
    save(fig,'pixel-fit')
if __name__=='__main__':centroids();leverage()
