from plates import *
def run():
    d=csv('ambiguity/paths')
    f,(a,b)=two(h=4.2,w=(1,1.05))
    head(a,'A.  A common tag path')
    t=d.t_s
    for tag,c,label,style in [('wall_xz_m_left',IR,'Left hit','-'),('wall_xz_m_right',IMU,'Right hit','-'),('tag_x_m',UWB,'Tag','--')]:
        a.plot(t,(d[tag]-d.tag_x_m)*1e3,color=c,ls=style,label=label,lw=1.9)
    a.fill_between(t,-50,50,color=TINT,zorder=-4)
    a.set(xlim=(0,2),ylim=(-103,103),xticks=[0,.5,1,1.5,2],ylabel='Wall X relative to tag (mm)',xlabel='Time without optics (s)')
    a.legend(loc='upper left',fontsize=10.5)
    a.text(1.94,-41,'±50 mm',fontsize=10,ha='right',color=INK)
    head(b,'B.  Half the separation')
    for key,c,label in [('wall_xz_m',BAD,'Wall'),('tip_m',LH,'Tip'),('center_m',INK,'Centre')]:
        y=d[key+'_half_mm'].values
        b.plot(t,y,color=c,lw=2.0)
        b.text(2.055,y[-1],f'{label}  {y[-1]:.2f}',fontsize=11,ha='left',va='center',color=c)
    b.axhline(20,lw=.8,color=MUTED,ls='--')
    b.axhline(50,lw=.8,color=MUTED,ls='--')
    b.set(xlim=(0,2.9),yscale='log',ylim=(.09,180),xticks=[0,.5,1,1.5,2],xlabel='Time without optics (s)',ylabel='Worst-case lower bound (mm)')
    b.set_yticks([.1,1,5,20,50,100],['0.1','1','5','20','50','100'])
    save(f,'same-history')
    d=array('ambiguity/window')
    f,(a,b)=two(h=4.3,w=(1,1.05))
    head(a,'A.  Equal range count, one tag')
    for name,label,c in [('still','Still',IMU),('surge','Variable X',UWB),('turn','Yaw',LH),('rich','Three axes',IR)]:
        s=d[name+'_single_2000_s']
        a.plot(1+np.arange(len(s)),np.maximum(s,1e-6),marker='o',ms=3.6,color=c,label=label,lw=1.65)
    a.axhline(1,color=MUTED,ls='--',lw=.9)
    a.set(xticks=[1,3,5,7,9,11,13,15],yscale='log',ylim=(4e-7,140),xlabel='Singular value index',ylabel='Whitened response per scaled perturbation')
    a.set_yticks([1e-6,1e-4,1e-2,1,100],['≤10⁻⁶','10⁻⁴','0.01','1','100'])
    a.legend(fontsize=10.7,loc='lower left')
    head(b,'B.  Which modes reach one noise unit?')
    table=csv('ambiguity/window').query('seconds==2 and motion=="rich"').set_index('plan').loc[['single','baseline','triangle','free_arm','single_sparse','single_quiet']]
    y=np.arange(len(table))
    b.barh(y,table['rank'],color=RULE,height=.51,label='Rank')
    b.barh(y,table.above_noise,color=IR,height=.51,label='Response ≥ 1')
    for i,(j,k) in enumerate(zip(table.above_noise,table['rank'])):
        b.text(j+.35,i,str(int(j)),fontsize=11,va='center',color=INK)
        b.text(k+.35,i,str(int(k)),fontsize=11,va='center',color=INK)
    b.set(xlim=(0,20),ylim=(5.6,-1.36),yticks=y,yticklabels=['Single','Two tags','Three tags','Free lever','4 Hz','6 mm noise'],xticks=[0,3,6,9,12,15,18],xlabel='Modes, three-axis motion')
    b.legend(loc='upper center',ncol=2,fontsize=10.4)
    save(f,'window-modes')
if __name__=='__main__':run()
