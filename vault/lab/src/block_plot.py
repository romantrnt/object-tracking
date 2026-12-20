"""Figures for a relative link and a disappearing reference."""
from plates import *
from diagrams import sheet,ray
from common import TIP,tr,get
def chain():
    fig,ax=sheet(3.66)
    ax.set(xlim=(0,32),ylim=(0,11))
    for x,title,caption in [(0,'A.  Room','Room pose'),(10.8,'B.  Block','Relative pose'),(21.6,'C.  Both','Registered pose')]:
        ax.text(x+.3,10.2,title,fontsize=17)
        if x:ax.plot([x-.38]*2,[.8,10.4],color=RULE,lw=.9)
        w=np.array([x+1.4,8.2]);b=np.array([x+1.4,3.1]);h=np.array([x+6.7,3.1]);u=np.array([x+8.65,8.15])
        if x!=10.8:
            ax.plot([x+.6,x+9.4],[8.2,8.2],color=INK,lw=1.1,zorder=1)
            ax.text(x+5.8,8.62,'Wall',color=MUTED,ha='center')
            ax.scatter(*w,s=84,marker='s',color=IR,zorder=7)
            ax.text(w[0]+(-.22 if x==0 else .56),7.45,'W',ha='center',color=IR)
            ax.scatter(*u,facecolors='#ffffff',edgecolors=INK,s=62,zorder=6,lw=1.5)
            ray(ax,h,u,INK,width=1.05)
            if x==0:ray(ax,w+[.25,-.25],h+[-.25,.25],IR)
            else:ray(ax,w-[0,.3],b+[0,.35],IR)
        if x!=0:
            ax.scatter(*b,s=110,color=IMU,marker='D',zorder=8)
            ax.text(*[b[0],2.15],'B',color=IMU,ha='center')
            ray(ax,b+[.28,0],h-[.4,0],TEAL,width=1.9)
            ax.text(x+4.11,3.48,'Relative',ha='center',color=TEAL,fontsize=12)
        if x==10.8:
            ax.text(x+5.05,8.15,'Unknown room pose',color=MUTED,ha='center')
            sh=np.array([1.1,2.45])
            ax.plot(*np.stack((b+sh,h+sh)).T,color=TEAL,lw=1.4,ls='--')
            for q,c,m in [(b,IMU,'D'),(h,INK,'o')]:
                ax.scatter(*(q+sh),s=80,marker=m,facecolors='#ffffff',edgecolors=c,zorder=7,lw=1.6)
                ray(ax,q+[.13,.37],q+sh-[.13,.37],MUTED,style=':',width=1.2)
        elif x==0:ax.text(x+2.3,4.18,'Direct',color=IR,ha='center')
        else:ax.text(x+2.,5.46,'Block pose',ha='left',color=IR)
        ax.scatter(*h,s=114,color=INK,zorder=7)
        ax.text(h[0],2.15,'H',ha='center')
        ax.text(x+5,.52,caption,ha='center',fontsize=14)
    save(fig,'moving-reference')
def effect():
    d=csv('block/summary').set_index('case')
    c=csv('block/contrasts')
    fig,(a,b)=two((1.1,1),4.3)
    head(a,'A.  Peak wall distance')
    keys=['room','direct_pose','registered_pose','position_only','registered_axis','axis_slip','pose_skew']
    names=['Room + radio','Direct pose','Block pose','Block position','Block attitude','Attitude, 0.5° slip','Pose, 10 ms error']
    colors=[UWB,IR,TEAL,TEAL,TEAL,BAD,BAD]
    for j,(k,name,col) in enumerate(zip(keys,names,colors)):
        value=d.loc[k,'peak_wall_mm']
        a.plot([0,value],[j]*2,lw=1.4,color=col)
        a.scatter(value,j,color=col,s=31,zorder=3)
        a.text(value+1.6,j,f'{value:.1f}',color=col,va='center',ha='left',fontsize=11)
    a.set(yticks=np.arange(len(keys)),yticklabels=names,xlim=(0,61),ylim=(6.5,-.52),xlabel='Median of 64 peaks (mm)')
    a.grid(False);a.grid(axis='x')
    a.axvline(50,color=MUTED,lw=.85,ls='--')
    head(b,'B.  Is the direction better?')
    x=[.1,.25,.5,1.,2.]
    keys=['axis_010','axis_025','registered_axis','axis_100','axis_200']
    v=c[c.metric=='peak_direction_deg'].set_index('case').loc[keys]
    y=v.median_delta
    b.axhline(0,color=MUTED,lw=1)
    b.errorbar(x,y,[y-v.lo,v.hi-y],color=TEAL,fmt='o-',capsize=4,ms=5)
    b.set_xscale('log',base=2)
    b.set(xticks=x,xticklabels=['0.1','0.25','0.5','1','2'],xlim=(.076,2.6),ylim=(-.154,.045),
          ylabel='Paired change in peak angle (°)',xlabel='Relative angle SD per axis (°)')
    b.text(.09,.025,'Worse',color=BAD,fontsize=11)
    b.text(1.93,-.132,'Better',color=TEAL,ha='right',fontsize=11)
    save(fig,'block-effect')
def anchor():
    d=array('block/coast')
    fig,(a,b)=two(h=4.25)
    head(a,'A.  Both optical paths close')
    head(b,'B.  Error in the estimated gyro bias')
    t=np.arange(200)*.01
    keys=[('no_link',UWB,'Room','-'),('coast',TEAL,'Tight prior','-'),('loose',IMU,'Loose prior','--'),('optimistic',BAD,'Overconfident','-')]
    for k,c,label,style in keys:
        z=d[k]
        a.plot(t,np.median(z[...,1],axis=1),color=c,ls=style,label=label)
        b.plot(t,np.median(z[...,3],axis=1),color=c,ls=style,label=label)
    a.set(ylabel='Median wall distance (mm)',xlabel='Time since loss (s)',xlim=(0,2),ylim=(0,82))
    a.legend(loc='upper left',ncol=2,fontsize=10.2,handlelength=1.6,columnspacing=1)
    b.set(ylabel='Median angular rate bias error (°/s)',xlabel='Time since loss (s)',xlim=(0,2),ylim=(0,.35))
    b.text(.1,.319,'Understated prior uncertainty',color=BAD,fontsize=11.7)
    save(fig,'coast')
if __name__=='__main__':chain();effect();anchor()
