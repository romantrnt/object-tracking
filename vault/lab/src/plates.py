"""Research plates from saved samples and event ledgers. No hand-entered curves."""
from ink import *
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle,Circle,FancyArrowPatch
from common import RUN,NODES
def csv(name):return pd.read_csv(RUN/(name+'.csv'))
def array(name):return np.load(RUN/(name+'.npz'))
def two(w=(1,1),h=3.8):
    return plt.subplots(1,2,figsize=(10.45,h),width_ratios=w,layout='constrained')
def head(ax,title):ax.set_title(title,loc='left')
def field():
    a=array('geometry/grid')
    fig,(left,right)=two(h=4.7)
    colors=LinearSegmentedColormap.from_list('bounds',['#193d64','#287daa','#7bb3c0','#faf6e9','#e8b884','#ac4329','#782114'])
    colors.set_bad('#515960')
    for ax,tag,title in [(left,'4','A.  Four upper cameras'),(right,'9','B.  Both tiers and ceiling')]:
        head(ax,title)
        dat=a[tag+'_screen'][1]
        im=ax.imshow(dat,cmap=colors,interpolation='nearest',extent=(0,10,0,10),vmin=2,vmax=16)
        ax.grid(False)
        xx,yy=np.meshgrid(a['x'],a['y'])
        c=ax.contour(xx,yy,dat,levels=[4,6,8,10,12,14],linewidths=.6,colors=['#fffbf3','#fffbf3','#232629','#232629','#232629','#fffbf3'],linestyles='solid',alpha=.91)
        ax.clabel(c,fmt='%d',fontsize=10,inline=True)
        ax.plot([2,8],[3.4,3.4],color='#232629',lw=3.5)
        ax.text(5,3.4,'  Screen  ',color='#faf8f5',ha='center',va='center',bbox=dict(boxstyle='square,pad=.10',fc='#232629',ec='none'),fontsize=10)
        ax.set(xticks=range(0,11,2),yticks=range(0,11,2),xlabel='X (m)',ylabel='Y (m)')
        idx=[0,1,2,3]+([8] if tag=='9' else [])
        ax.scatter(*NODES[idx,:2].T,edgecolors='#151617',facecolors='#fffefb',s=45,lw=1.3,zorder=4)
    cb=fig.colorbar(im,ax=[left,right],shrink=.88,aspect=22,ticks=np.arange(2,17,2),extend='max')
    cb.outline.set_visible(False);cb.set_label('Position RMS bound (mm)')
    save(fig,'room-slice')

def bearings():
    f=array('geometry/rays')
    fig,(left,right)=two(h=3.9)
    head(left,'A.  Error across 6,144 points')
    for key,color,name,style in [('top',MUTED,'Upper four','--'),('pick',IR,'Selected four','-'),('all',LH,'All nine','-'),('common',BAD,'Common shift',':')]:
        e=1000*np.linalg.norm(f[key]-f['truth_m'],axis=1)
        left.step(np.sort(e),100*np.arange(1,len(e)+1)/len(e),color=color,ls=style,label=name)
    left.set(xlim=(0,40),ylim=(0,103),yticks=[0,25,50,75,95],xlabel='Position error (mm)',ylabel='Points at or below (%)')
    left.axvline(20,color=IMU,lw=1.1,ls=':')
    left.legend(loc='center',bbox_to_anchor=(.64,.34),fontsize=10.7)
    head(right,'B.  A fixed layout trained in the west')
    b=csv('geometry/rays').set_index('strategy').loc[['top','pick','trained','all']]
    x=np.arange(len(b))
    for i,(k,c,name) in enumerate([('train',IR,'West'),('holdout',UWB,'East')]):
        y=b['x_'+k+'_p95_mm'].to_numpy()
        pos=x+(i-.5)*.37
        right.bar(pos,y,width=.34,color=c,label=name)
        for p,t in zip(pos,y):right.text(p,t+.52,f'{t:.1f}',color=c,ha='center',fontsize=10)
    right.set(xticks=x,xticklabels=['Upper','Selected','Fixed','Nine'],ylim=(0,22.2),ylabel='Spatial and noise P95 (mm)',xlabel='Camera subset')
    right.legend(loc='upper left',ncol=2)
    save(fig,'bearing-trials')
def timing():
    d=array('timing/fixed_gain')
    fig,(a,b)=two(w=(1.07,1),h=3.75)
    h=d['time_ms']/1000
    head(a,'A.  Loss of both optical paths')
    head(b,'B.  First crossing of 20 mm')
    for ax,window in [(a,(3.82,6.2)),(b,(4.06,4.36))]:
        ax.set(xlim=window,xlabel='Time (s)',ylabel='Tip error (mm)')
        ax.axhline(20,color=BAD,lw=1.15,ls='--')
        for m,c,name in [(7,IMU,'IMU alone'),(3,UWB,'IMU and radio')]:
            ax.plot(h,d['tip_mm'][:,m],color=c,label=name)
            if ax is b:
                ix=np.flatnonzero(d['tip_mm'][:,m]>20)[0]
                ax.scatter(h[ix],d['tip_mm'][ix,m],s=32,color=c,zorder=6)
                ax.annotate(f'{h[ix]:.3f} s',(h[ix],d['tip_mm'][ix,m]),xytext=((-46,20) if m==3 else (12,-23)),
                    textcoords='offset points',color=c,fontsize=12,arrowprops=dict(arrowstyle='-',color=c))
        if ax is a:
            ax.axvspan(4.074,6.008,color=TINT,zorder=-3)
            ax.legend(loc='upper left')
            ax.set(ylim=(0,650))
            ax.text(4.17,377,'Output held',color=MUTED,fontsize=12)
        else:
            ax.set(ylim=(0,60),xticks=[4.1,4.2,4.3])
            sel=np.flatnonzero((d['axes'][:,3]!=0)&(h>=4.06)&(h<4.36))
            ax.scatter(h[sel],np.full(len(sel),3),color=UWB,marker='|',s=45,label='Radio accepted',zorder=4)
            ax.legend(loc='upper left')
    save(fig,'first-crossing')
def arrivals():
    pkt=csv('chain/ranges-packets')
    fig,axs=two(w=(1,1),h=3.28)
    for ax,left,title in zip(axs,[1.37,3.37],['A.  Into the gap','B.  Out of the gap']):
        head(ax,title)
        ax.set(yticks=[3,2,1,0],yticklabels=['IMU','IR','LH','UWB'],xlim=(left,left+.30),ylim=(-.4,3.4),xlabel='Time (s)')
        ax.set_xticks(np.arange(round(left+.03,2),left+.32,.05))
        ax.axvline(left+.13,color=MUTED,lw=1,ls='--')
        t=np.arange(1,421)*.01
        ax.scatter(t,np.full(len(t),3),s=13,color=IMU)
        for j,code,c in [(2,1,IR),(1,2,LH),(0,4,UWB)]:
            d=pkt[pkt.bit==code]
            x=d.capture_tick.to_numpy()*.01;y=d.delivery_tick.to_numpy()*.01
            for x1,x2 in zip(x,y):
                if x2<left or x1>left+.30:continue
                ax.plot([x1,x2],[j,j],color=c,lw=1)
                ax.scatter(x1,j,s=20,facecolors='white',edgecolors=c,zorder=5)
                ax.scatter(x2,j,s=22,color=c,zorder=6)
        for tick,color in zip(ax.get_yticklabels(),[IMU,IR,LH,UWB]):tick.set_color(color)
    save(fig,'packet-clocks')
def fusion():
    f=csv('chain/draws')
    tab=f.pivot(index='draw',columns='mode',values='tip_mm')
    fig,(a,b)=two(h=4)
    head(a,'A.  With the same inertial errors')
    x=tab.inertial.to_numpy();y=tab.ranges.to_numpy()
    a.plot([0,110],[0,110],lw=1.15,ls='--',color=MUTED)
    a.axhline(20,color=IMU,ls=':')
    a.scatter(x,y,c=np.where(y<x,UWB,BAD),s=32,zorder=5,edgecolor='white',lw=.55)
    a.set(xlim=(0,112),ylim=(0,64),xlabel='IMU alone, peak tip error (mm)',ylabel='With clean ranges (mm)')
    a.text(4,56,'4 worse',color=BAD)
    a.text(73,8,'28 better',color=UWB)
    head(b,'B.  Wall seen 30 ms later')
    for j,(kind,color,name) in enumerate([('ranges',TEAL,'Clean'),('biased',BAD,'Biased')]):
        g=f[f['mode']==kind]
        for i,row in g.iterrows():b.plot([j*3,j*3+1],[row.hold30_mm,row.predict30_mm],color=color,alpha=.28,lw=.9)
        v=g[['hold30_mm','predict30_mm']].median().to_numpy()
        b.plot([j*3,j*3+1],v,'o-',color=color,ms=5,lw=2.1)
        b.text(j*3+.5,273,name,color=color,ha='center',va='center')
        for k,val in enumerate(v):b.text(j*3+k+(.12 if k else -.12),val,f'{val:.0f}',color=color,ha=('left' if k else 'right'),va='center',fontsize=11)
    b.set(xticks=[0,1,3,4],xticklabels=['Hold','Predict','Hold','Predict'],xlim=(-.82,4.82),ylim=(0,297),yticks=np.arange(0,251,50),ylabel='Peak wall error (mm)',xlabel='Display policy')
    save(fig,'paired-fusion')
def bias():
    f=csv('extensions/summary')
    fig,(a,b)=two(h=3.9)
    head(a,'A.  Bias added on N1 and N5')
    head(b,'B.  Which ranges are rejected?')
    for mode,c,n,ls in [('plain',MUTED,'Plain','--'),('gate',UWB,'Hard gate','-'),('cauchy',TEAL,'Cauchy','-.')]:
        g=f[f['mode'].str.startswith(mode+'_')]
        a.plot(g.bias_mm,g.median_peak_mm,ls=ls,marker='o',ms=3.4,color=c,label=n)
        if mode=='gate':
            for key,color,name in [('biased',BAD,'Biased nodes'),('clear',IR,'Other nodes')]:
                b.plot(g.bias_mm,g[key+'_rejected_pct'],color=color,marker='o',ms=3.4,label=name)
    for ax in (a,b):
        ax.set(xlabel='Per-range offset (mm)',xticks=[0,90,180,270,360,450])
        ax.legend(loc='upper left',fontsize=11.5)
    a.set(ylabel='Median peak tip error (mm)',ylim=(0,355))
    b.set(ylabel='Hard-gate rejection (%)',ylim=(-5,106))
    b.annotate('3.63%',(90,3.6328),xytext=(-16,33),textcoords='offset points',color=BAD,arrowprops=dict(arrowstyle='-',color=BAD))
    save(fig,'weak-bias')
def mechanics():
    d=csv('mujoco/pivot')
    fig,(a,b)=two(h=3.8)
    head(a,'A.  The same body, two sites')
    a.plot(d.time_s,d.specific_force_x,color=IMU,label='IMU centre')
    a.plot(d.time_s,d.tip_force_x,color=IR,ls='--',label='Tip')
    a.set(ylim=(-.60,.76),ylabel='Body X specific force (m/s²)',xlabel='Time (s)',xlim=(0,6))
    a.legend(loc='upper right',ncol=2)
    head(b,'B.  Position at two distances')
    b.plot(d.time_s,d.wall_x_m,color=LH,label='Ray on wall')
    b.plot(d.time_s,d.tip_m_x,color=IR,ls='--',label='Tip')
    b.set(ylim=(2.35,5.94),xlabel='Time (s)',ylabel='World X (m)',xlim=(0,6))
    b.legend(loc='upper right',ncol=2)
    save(fig,'mechanical-lever')
if __name__=='__main__':
    import sys
    for func in [field,bearings,timing,arrivals,fusion,bias,mechanics]:
        if len(sys.argv)==1 or func.__name__ in sys.argv[1:]:
            print(func.__name__,flush=True)
            func()
