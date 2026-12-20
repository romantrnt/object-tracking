"""Return spread, without forcing the instruments into a common origin."""
from plates import *
def plot():
    t=csv('vive/return-trials')
    s=csv('vive/summary')
    f,(a,b)=two(h=4.5)
    head(a,'A.  From a quiet hold to a return')
    y=np.arange(6)
    for k,color,marker,name in [('within_p95_mm',IR,'o','Inside holds, P95'),('diameter_mm',LH,'D','Return diameter')]:
        a.scatter(s[k],y,marker=marker,c=color,s=48,zorder=3,label=name)
    a.hlines(y,s.within_p95_mm,s.diameter_mm,lw=2,color=RULE)
    a.set(yticks=y,yticklabels=['8   Fixed','9   Moved','10   Moving','11c   5 m','12c   New unit','13c   PPT'],xscale='log',xlim=(.18,4010),ylim=(5.55,-1.35),xlabel='3D distance (mm)')
    a.set_xticks([.3,1,10,100,1000],['0.3','1','10','100','1,000'])
    a.legend(loc='upper center',ncol=2,fontsize=10.4,handletextpad=.15,columnspacing=.5)
    head(b,'B.  One stand, two instruments')
    u=t.query('fig=="12c"')
    v=t.query('fig=="13c"')
    b.vlines(u.trial,v.offset_mm,u.offset_mm,lw=1.4,color=RULE)
    b.scatter(u.trial,u.offset_mm,c=LH,marker='D',label='Vive 2',s=38,zorder=3)
    b.scatter(v.trial,v.offset_mm,c=IR,label='WorldViz',s=37,zorder=3)
    b.set(xlim=(.1,20.9),xticks=[1,5,10,15,20],yscale='log',ylim=(.14,1300),xlabel='Return trial',ylabel='Distance to the instrument mean (mm)')
    b.set_yticks([.2,1,10,100,1000],['0.2','1','10','100','1,000'])
    b.legend(loc='upper right',ncol=2,fontsize=10.6,columnspacing=.6,handletextpad=.2)
    save(f,'paired-returns')
    r=csv('vive/radius')
    f,(a,b)=two(h=4.2)
    head(a,'A.  Checking the trial number')
    q=t.query('fig=="11c"')
    a.plot(q.trial,q.y_mm/10,ls='-',lw=1.,c=MUTED)
    a.scatter(q.trial,q.y_mm/10,c=LH,s=29,zorder=3)
    for i,dx,dz,color in [(16,-3,15,LH),(18,-1,27,BAD),(19,0,16,LH)]:
        val=q[q.trial==i].y_mm.item()/10
        a.annotate(str(i),(i,val),xytext=(i+dx,val+dz),ha='center',fontsize=11.5,color=color,
            arrowprops=dict(arrowstyle='-',lw=.9,color=color,shrinkA=0,shrinkB=4))
    a.set(xlim=(.5,20.5),ylim=(-45,187),xticks=[1,5,10,15,20],xlabel='Trial in the original file',ylabel='Vertical offset from mean (cm)')
    head(b,'B.  One reference for several returns')
    for k,c,m,label in [('8',LH,'o','Fixed HMD'),('fixed-tip',UWB,'D','Fixed tip'),('13c',IR,'s','PPT')]:
        g=r[r.fig==k].iloc[1:]
        b.plot(g.n,g.r_mm,marker=m,markersize=4,lw=1.5,c=c,label=label)
    b.axhline(20,c=BAD,ls='--',lw=1)
    b.set(xlim=(1,20.6),ylim=(-3,104),xticks=[2,5,10,15,20],ylabel='Smallest radius (mm)',xlabel='Number of returns to include')
    b.legend(loc='upper right',fontsize=10.1)
    save(f,'return-radius')
if __name__=='__main__':plot()
