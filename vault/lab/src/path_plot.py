"""Cao & Dhekne (CC BY 4.0), directed path score and an order control."""
from plates import *

def draw():
    v=csv('channel/correspondence')
    x=v[v.kind=='archive'].copy()
    s=csv('channel/score')
    fig,(a,b)=two(w=(1.,1.46),h=4.18)
    head(a,'A.   A fixed shape')
    head(b,'B.   A different order')
    w=x[['grid_x_m','grid_z_m']].values*1000
    k=1560
    p=x[['crop_x_m','crop_z_m']].values*1000
    a.plot(*p.T,color=IR,lw=1.3,label='Optical marker')
    a.plot(*w.T,color=UWB,lw=1.05,label='Radio')
    a.plot([p[k,0],w[~k,0]],[p[k,1],w[~k,1]],color=BAD,ls='--',lw=1.5)
    for pt,col in [(w[~k],BAD),(p[k],IR),(w[k],UWB)]:
        a.plot(*pt,marker='o',markersize=5.5,c=col,mec='white',mew=.55)
    a.set(aspect='equal',xlabel='Centred X (mm)',ylabel='Centred Z (mm)',xlim=(-155,210),ylim=(-150,207),
          xticks=[-100,0,100,200],yticks=[-100,0,100,200])
    a.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17),columnspacing=.9)
    for field,c,lw,lab in [('start_back_mm',BAD,1.35,'Reversed'),('start_forward_mm',IR,1.6,'Recorded')]:
        b.plot(x.elapsed_s,x[field],color=c,lw=lw,label=lab)
    b.axvline(x.elapsed_s.iloc[k],color=MUTED,lw=.85,ls='--')
    b.scatter([x.elapsed_s.iloc[k]]*2,[x.start_back_mm.iloc[k],x.start_forward_mm.iloc[k]],s=25,color=[BAD,IR],zorder=4)
    b.text(x.elapsed_s.iloc[k]-.4,x.start_back_mm.iloc[k]-6,f'{x.start_back_mm.iloc[k]:.1f} mm',fontsize=11,color=BAD,ha='right',
           bbox=dict(facecolor='white',edgecolor='none',pad=.6))
    b.set(xlim=(-.15,21.7),ylim=(-4,385),xticks=np.arange(0,21,5),yticks=[0,100,200,300],
          xlabel='Time since the crop began (s)',ylabel='3D error at the same elapsed time (mm)')
    b.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17))
    save(fig,'path-order')
    fig,(a,b)=two(w=(1.1,1.1),h=3.95)
    for ax,test in zip((a,b),(1,3)):
        z=v[(v.kind=='replay')&(v.test==test)]
        head(ax,('A.   Five receivers' if test==1 else 'B.   Three receivers')+f'  ·  Test {test}')
        t=z.elapsed_s
        ax.axvspan(t[z.fit].max(),t[z.held_out].min(),color=TINT,ec='none')
        ax.plot(t,z.paired_mm,color=IR,lw=1.18,label='Full fit')
        ax.plot(t,z.prefix_mm,color=UWB,lw=1.32,label='Early fit')
        ax.axhline(20,c=BAD,ls='--',lw=.8)
        ax.text(.16,60,'Fit',color=MUTED,fontsize=11)
        ax.text(t[z.held_out].min()+.08,60,'Test',color=MUTED,fontsize=11)
        ax.set(xlabel='Time (s)',ylabel='Paired error (mm)',xlim=(0,t.max()),ylim=(0,max(67,z.prefix_mm.max()+5)))
        ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17))
    save(fig,'path-holdout')

if __name__=='__main__':draw()
