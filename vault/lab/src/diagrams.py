"""Geometric plates drawn from surveyed coordinates and recorded samples, in the source palette."""
from plates import *
from common import NODES,TIP,TAG,unit
from matplotlib.patches import Polygon,Ellipse
def ray(ax,start,end,c,style='-',width=1.55,scale=10,z=5):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=scale,color=c,lw=width,ls=style,shrinkA=2,shrinkB=1.4,zorder=z))
def sheet(h):
    fig=plt.figure(figsize=(10.6,h))
    ax=fig.add_axes([0,0,1,1]);ax.set_axis_off()
    return fig,ax
def room():
    fig,ax=sheet(4.26)
    ax.set(xlim=(-1.4,22.6),ylim=(-1.05,8.65))
    def proj(a):
        p=np.array(a)
        x,y,z=np.moveaxis(p,-1,0)
        return np.stack([x+.44*y,-.175*x+.315*y+1.31*z+1.35],-1)
    def line(p,q,c=RULE,lw=.84,ls='-',z=1):
        ax.plot(*proj([p,q]).T,color=c,lw=lw,ls=ls,zorder=z)
    def poly(v,c=TINT,edge=MUTED,z=1,alpha=1):
        ax.add_patch(Polygon(proj(v),closed=True,facecolor=c,edgecolor=edge,lw=1,alpha=alpha,zorder=z))
    corners=[[0,0,0],[10,0,0],[10,10,0],[0,10,0]]
    poly(corners,c='#ffffff')
    poly([[0,10,0],[10,10,0],[10,10,3],[0,10,3]],TINT,edge=MUTED,z=1)
    for i in range(1,10):
        line([0,i,0],[10,i,0],lw=.52);line([i,0,0],[i,10,0],lw=.52)
        line([i,10,0],[i,10,3],lw=.52)
    for h in [1,2]:line([0,10,h],[10,10,h],lw=.52)
    for i,p in enumerate(corners):
        a,b=np.array(p)+[0,0,3],np.array(corners[(i+1)%4])+[0,0,3]
        line(p,a,MUTED,.8,'--' if i<2 else '-')
        line(a,b,INK,.85,'--' if i!=2 else '-')
    raw=array('timing/fixed_gain')
    P=raw['truth'][:,:3];T=raw['true_wall']
    W=np.c_[T[:,0],np.full(len(T),10),T[:,1]]
    idx=1350
    ax.plot(*proj(W).T,color=INK,lw=1.42,zorder=3)
    ax.plot(*proj(P).T,color=MUTED,lw=1.05,ls=(0,(1.7,2)),zorder=2)
    screen=[[2,3.4,0],[8,3.4,0],[8,3.4,2.4],[2,3.4,2.4]]
    poly(screen,TINT,MUTED,z=3,alpha=.9)
    tip=proj(P[idx]);wall=proj(W[idx])
    screenhit=NODES[0]+(P[idx]-NODES[0])*(3.4-NODES[0,1])/(P[idx,1]-NODES[0,1])
    assert 2<screenhit[0]<8 and 0<screenhit[2]<2.4
    ray(ax,tip,proj(NODES[8]),IR)
    ray(ax,proj(NODES[3]),tip,LH,'--')
    ray(ax,tip,proj(NODES[5]),UWB,':',1.8)
    ray(ax,tip,wall,INK,'-',1.15,10)
    ax.scatter(*wall,s=35,facecolors='#ffffff',edgecolors=INK,zorder=8,lw=1.7)
    line(NODES[0],screenhit,BAD,1.2,'--',5)
    ax.scatter(*proj(screenhit),marker='x',color=BAD,zorder=6,s=40,lw=1.4)
    for j,pos in enumerate(NODES):
        x,y=proj(pos)
        ax.scatter(x,y,s=25,color=INK,zorder=6,edgecolor='#ffffff',lw=.8)
        dx=.17 if j in (1,2,5,6,8) else -.17
        dx,dy=[(-.13,-.22),(.18,-.36),(-.15,.12),(.18,0.),(.25,.08),(-.12,-.28),(.15,.08),(.18,.22),(.17,.07)][j]
        ax.text(x+dx,y+dy,f'N{j+1}',ha='left' if dx>0 else 'right',va='center',color=INK,fontsize=10.6,zorder=7,bbox=dict(facecolor=TINT if j in [2,3,6] else '#ffffff',edgecolor='none',pad=.15,alpha=.94))
    ax.scatter(*tip,s=66,facecolor=IMU,edgecolor='#ffffff',lw=1.5,zorder=10)
    ax.text(*proj([5,.02,-.35]),'10 m',rotation=-10,color=MUTED,ha='center',va='center',fontsize=11)
    ax.text(*proj([10.56,5,0]),'10 m',rotation=34,color=MUTED,ha='center',va='center',fontsize=11)
    # Project orthogonal direction arrows from the same basis as the room.
    ref=np.array([-.94,-.43,0.])
    for j,axis in enumerate('XYZ'):
        d=proj(np.eye(3)[j])-proj(np.zeros(3))
        q=proj(ref)+unit(d)*.76
        ray(ax,proj(ref),q,MUTED,width=.95,scale=7,z=5)
        ax.text(*(q+unit(d)*.20),axis,color=MUTED,va='center',ha='center',fontsize=10.2)
    ax.plot([15.86,15.86],[-.12,7.54],lw=.8,color=RULE)
    ax.text(16.46,7.01,'Measurements',color=INK,fontsize=17.5)
    for i,(c,lab,desc,ls) in enumerate([(IR,'IR camera','Light from the body','-'),(LH,'Lighthouse','Sweep to the body','--'),(UWB,'UWB','Range to an anchor',':'),(IMU,'IMU','Force and angular rate','-')]):
        yy=5.92-i*1.37
        ax.plot([16.50,17.22],[yy,yy],color=c,ls=ls,lw=1.8)
        ax.text(17.5,yy,lab,color=c,va='center',fontsize=14.2)
        ax.text(17.5,yy-.52,desc,color=MUTED,va='center',fontsize=11.4)
    ax.plot([16.48,22.2],[.64,.64],color=RULE,lw=.8)
    ax.scatter(16.89,.07,marker='x',color=BAD,s=36,lw=1.3)
    ax.text(17.5,.07,'Screen intercept',color=BAD,va='center',fontsize=12)
    save(fig,'room-frame')
def wand():
    fig,ax=sheet(4.03)
    ax.set(xlim=(-240,238),ylim=(-88,87))
    def line(x,y,u,v,c=MUTED,w=.85,ls='-'):
        ax.plot([x,u],[y,v],color=c,lw=w,ls=ls,zorder=2)
    def dimension(x,u,v,name):
        for xx in [x,u]:line(xx,v-3,xx,v+3)
        ax.annotate('',(x,v),(u,v),arrowprops=dict(arrowstyle='<->',color=MUTED,lw=.9,shrinkA=.5,shrinkB=.5))
        ax.text((x+u)/2,v+1.5,name,ha='center',va='bottom',color=INK,fontsize=12.3)
    c=array('camera/centroids')
    sites=c['led_local_m']*1000
    y=sites[:,1]
    lo,hi=360*np.array([.51,.87]) - 180
    ax.add_patch(Rectangle((-180,-20),360,40,fc=TINT,ec=INK,lw=1.05))
    for z in [-14,14]:line(-180,z,180,z,RULE)
    ax.add_patch(Rectangle((lo,-25),hi-lo,50,fc=BAD,ec='none',alpha=.12))
    for x in [lo,hi]:line(x,-25,x,25,BAD,.8,'--')
    line(-187,0,225,0,MUTED,.7,'-.')
    for i,(x,z) in enumerate(zip(y,sites[:,2])):
        z=21 if z>0 else -21
        masked=lo-1e-8<=x<=hi+1e-8
        ax.scatter(x,z,facecolor=IR if not masked else '#ffffff',edgecolor=BAD if masked else IR,s=55,marker='o',zorder=3,lw=1.2)
        if masked:ax.scatter(x,z,color=BAD,s=22,marker='x',zorder=4,lw=1.05)
        ax.text(x,z*1.48,str(i+1),color=BAD if masked else IR,va='center',ha='center',fontsize=11.5)
    tag=TAG[1]*1000;tip=TIP[1]*1000
    ax.scatter(tag,0,marker='D',s=59,color=UWB,zorder=4)
    ax.scatter(0,0,marker='s',s=67,color=IMU,zorder=4)
    ax.scatter(tip,0,s=54,color=INK,zorder=5)
    ray(ax,[184,0],[228,0],IMU,scale=10)
    for x,label,col in [(tag,'Tag',UWB),(0,'IMU',IMU),(tip,'Tip',INK)]:
        ax.text(x-(11 if x==tip else 0),5,label,color=col,fontsize=13,va='bottom',ha='center')
    ax.text(207,6,'+Y',color=IMU,fontsize=12,ha='center')
    for x in [tag,0,tip]:line(x,-6,x,-50,MUTED,.7,':')
    dimension(tag,0,-50,'80 mm');dimension(0,tip,-50,'180 mm')
    dimension(-180,180,-73,'360 mm')
    for x in [-180,180]:line(x,-23,x,-73,MUTED,.65,':')
    dimension(lo,hi,46,'129.6 mm')
    ax.text((lo+hi)/2,65,'Grip centre  69%',color=BAD,ha='center',fontsize=13)
    ax.text(-180,63,'IR emitters',color=IR,fontsize=15)
    ax.text(-180,47,'Labels 1, 2, 5 and 6 remain clear',color=MUTED,fontsize=11.7)
    ax.add_patch(Circle((-211,0),20,edgecolor=INK,fc=TINT,lw=1))
    for i,(x,u,z) in enumerate(sites):
        masked=lo-1e-8<=u<=hi+1e-8
        ax.scatter(-211+x,z,facecolor=BAD if masked else IR,edgecolor='#ffffff',lw=.5,s=27,zorder=5)
    save(fig,'wand')
if __name__=='__main__':room();wand()
