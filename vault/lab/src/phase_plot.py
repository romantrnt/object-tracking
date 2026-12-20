from plates import *
def main():
    e=csv('channel/erasures-by-record')
    b=csv('channel/branch-counts')
    fig,(a,c)=two(w=(1.16,1),h=4.55)
    head(a,'A.   First phase after a gap')
    head(c,'B.   One admissible cycle count')
    u=e.groupby(['policy','missed']).sum(numeric_only=True)
    for code,label,col in [('released','Archive rule',BAD),('project','Last step',IMU),('short','Shortest arc',IR),('slope5','Five points',UWB)]:
        z=u.loc[code]
        a.plot(z.index,100*z.over_half/z.blocks,'o-',color=col,label=label,ms=4.2)
    for v,col in [(.35,LH),(.65,IR),(1.45,BAD)]:
        f=b[(b.guard_mm==4.)&(b.max_speed_m_s==v)].groupby('missed').sum(numeric_only=True)
        c.plot(f.index,100*f.unique/f.total,'o-',color=col,label=f'{v:.2f} m/s',ms=4.3)
    a.set(ylabel='Over half a wavelength (%)',ylim=(-.64,31),yticks=np.arange(0,31,5))
    c.set(ylabel='Admitted returns (%)',ylim=(-2,104),yticks=[0,25,50,75,100])
    for ax in (a,c):
        ax.set(xlabel='Consecutive missed packets',xticks=[1,2,3,4,6,8,12],xlim=(.55,12.45))
        ax.legend(loc='upper center',bbox_to_anchor=(.5,-.16),ncol=2,handlelength=1.4,columnspacing=1.15,fontsize=11.2)
    save(fig,'phase-return')
if __name__=='__main__':main()
