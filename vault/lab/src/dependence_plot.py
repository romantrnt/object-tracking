from plates import *
def run():
    f,(a,b)=two(h=4.25)
    head(a,'A.  What does one more report add?')
    t=csv('opaque/controls')
    for key,c,label,ls in [('independent',IR,'Independent','-'),('serial',LH,'Serial','-'),('shared',UWB,'Shared + serial','-'),('copies',IMU,'Copies','--')]:
        v=t.query('case==@key and method=="naive"')
        a.plot(v.n_reports,v.independent_equiv,ls,color=c,lw=1.7,marker='o',ms=4,label=label)
    a.set(yscale='log',ylim=(.85,72),xlim=(0,61),xlabel='Reports after the first estimate',ylabel='Independent equivalents')
    a.set_yticks([1,2,4,8,16,32,61],['1','2','4','8','16','32','61'])
    a.legend(loc='upper left',fontsize=10.5)
    head(b,'B.  Does the 95% region contain truth?')
    y=np.arange(5)
    for name,i,c,label in [('naive',-.23,BAD,'Independent model'),('ci',0,UWB,'CI'),('joint',.23,IR,'Known correlation')]:
        table=t[(t.method==name)&(t.n_reports==60)]
        b.barh(y+i,table.within_95*100,color=c,height=.19,label=label)
    b.axvline(95,lw=.94,color=INK,ls=':')
    b.set(yticks=y,yticklabels=['Independent','Serial','Shared','Copies','+30 mm'],xlim=(0,101),ylim=(4.58,-1.56),xlabel='Trials inside nominal region (%)')
    b.grid(False);b.grid(axis='x')
    b.legend(loc='upper center',fontsize=9.6,ncol=2,handlelength=1,columnspacing=.68)
    save(f,'dependent-poses')
if __name__=='__main__':run()
