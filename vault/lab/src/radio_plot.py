from plates import *
from cttc import setup,SITES
def render():
    u=csv('radio-data/by-setup').set_index('scenario').loc[['B','D','C1','C2','A1','A2','A3','A4']]
    f,(a,b)=two(w=(1.18,1),h=4.75)
    head(a,'A.  Received coordinates')
    y=np.arange(8)
    a.hlines(y,u.xy_mm,u.xyz_mm,color=RULE,lw=2)
    for z,c,l,m in [('xy_mm',IR,'Horizontal','o'),('xyz_mm',UWB,'3D','D')]:
        a.scatter(u[z],y,color=c,s=42,marker=m,label=l,zorder=2)
    a.axvline(20,color=BAD,ls='--',lw=1)
    a.set(yticks=y,yticklabels=u.index,ylim=(7.55,-1.35),xscale='log',xlim=(10,10000),xlabel='Median position error (mm)')
    a.set_xticks([10,20,100,1000,10000],['10','20','100','1,000','10,000'])
    a.legend(loc='upper center',ncol=2,fontsize=10.6)
    head(b,'B.  All logged events')
    b.barh(y,100*u.coverage,color=RULE,height=.59,label='Position available')
    b.barh(y,100*u.within20_xy/u.epochs,color=IR,height=.59,label='Horizontal ≤ 20 mm')
    b.barh(y,100*u.within20_xyz/u.epochs,color=UWB,height=.59,label='3D ≤ 20 mm')
    b.set(yticks=y,yticklabels=u.index,xlim=(0,105),ylim=(7.55,-1.63),xlabel='Fraction of logged events (%)')
    b.text(9,7,'495 / 6,587 available',va='center',color=BAD,fontsize=11)
    b.legend(loc='upper center',fontsize=9.7,handlelength=.9,columnspacing=.9,ncol=2)
    save(f,'radio-quality')
    f,(a,b)=two(w=(1,1),h=4.45)
    head(a,'A.  Same room, different supports')
    _,ref,loc=setup()
    a.plot([0,0,6.6071,6.6071,0],[0,8.6048,8.6048,0,0],c=RULE,lw=1.35)
    for k,c,m,s in [('B',IR,'o',72),('A3',BAD,'s',42),('A4',UWB,'x',65)]:
        pts=np.stack([loc[j] for j in SITES[k].split()])
        for p in pts:a.plot([ref[0],p[0]],[ref[1],p[1]],c=c,alpha=.66,ls='--',lw=.95,zorder=1)
        a.scatter(*pts[:,:2].T,s=s,c=c,marker=m,label=k,zorder=2)
    a.scatter(*ref[:2],s=50,color=INK,zorder=3);a.text(3.61,4.52,'Tag',fontsize=11.5)
    a.set(xlabel='Lab X (m)',ylabel='Lab Y (m)',xlim=(-.45,7.1),ylim=(-.45,9.8),aspect='equal')
    a.legend(loc='upper center',ncol=3,handletextpad=.18,fontsize=10.6,columnspacing=.67)
    head(b,'B.  High scores can accompany misses')
    q=csv('radio-data/by-quality')
    for key,c,m in [('B',IR,'o'),('D',LH,'v'),('A3',BAD,'s'),('A4',UWB,'x')]:
        z=q[q.scenario==key]
        b.scatter(z.q,z.xy_mm,color=c,s=15+60*np.sqrt(z.n/z.n.max()),label=key,marker=m)
    b.axvline(90,color=MUTED,lw=.9,ls='--')
    b.axhline(20,color=INK,lw=.85,ls=':')
    b.set(ylim=(5,15000),yscale='log',xlim=(min(60,q.q.min())-1,102),xticks=[20,40,60,80,90,100] if q.q.min()<=20 else [50,60,70,80,90,100],
        xlabel='Reported quality (0–100)',ylabel='Median horizontal error (mm)')
    b.set_yticks([10,20,100,1000,10000],['10','20','100','1,000','10,000'])
    b.legend(loc='upper left',bbox_to_anchor=(.21,1),ncol=2,fontsize=10.4,columnspacing=.7,handletextpad=.25)
    save(f,'radio-layout')
if __name__=='__main__':render()
