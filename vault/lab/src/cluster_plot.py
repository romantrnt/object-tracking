"""Diagnostics on the preselection innovations and on the cost of selecting a group."""
from plates import *
def render():
    s=csv('clusters/summary')
    z=s.query('case == "joint"').set_index('method')
    f,(a,b)=two(h=4.25)
    q=csv('clusters/masking').query('method=="hard"')
    head(a,'A.  The prior chooses the outlier')
    for start,color,shift,label in [('centred',IR,-.14,'Centred'),('drifted',BAD,.14,'420 mm east')]:
        g=q[q.start==start]
        a.bar(g.node+shift,np.sqrt(g.scalar_nis),color=color,width=.27,label=label)
    a.axhline(3,ls='--',lw=1,c=MUTED)
    a.set(xticks=np.arange(1,10),xticklabels=['1*','2','3','4*','5*','6','7','8*','9'],ylim=(0,6.7),xlabel='Anchor number   (* biased)',ylabel='Absolute standardized innovation')
    a.text(9.35,3.13,'3σ',color=MUTED,ha='right',fontsize=10.5)
    a.legend(loc='upper center',ncol=2,fontsize=10.8)
    head(b,'B.  How often does the state fit?')
    order=['plain','hard','soft','burst','side','oracle']
    names=['Plain','3σ','Soft','Burst','Face','Labels']
    y=np.arange(len(names))
    for case,marker,color,label in [('clear','o',IR,'Clear'),('joint','D',UWB,'Joint fault')]:
        u=s[s.case==case].set_index('method').loc[order]
        b.scatter(100*u.ellipsoid95,y,c=color,marker=marker,s=50,label=label,zorder=3)
    b.hlines(y,100*z.loc[order].ellipsoid95,95,color=RULE,lw=2)
    b.axvline(95,ls='--',lw=1,c=MUTED)
    b.set(xlim=(24,101),ylim=(5.55,-1.35),yticks=y,yticklabels=names,xlabel='Inside the nominal 95% ellipsoid (%)')
    b.legend(loc='upper left',ncol=2,fontsize=10.6,handletextpad=.12)
    save(f,'gate-choice')
    f,(a,b)=two(w=(1.03,1),h=4.35)
    head(a,'A.  Same marginal faults')
    d=csv('clusters/draws')
    for method,c,label in [('hard',IR,'3σ'),('side',UWB,'Face')]:
        for group,ls,name in [('joint','-','Joint'),('shuffled','--','Shuffled')]:
            p=np.sort(d[(d['case']==group)&(d.method==method)].peak_mm)
            a.step(p,np.arange(1,len(p)+1)/len(p)*100,where='post',ls=ls,color=c,label=label+' · '+name,lw=1.55)
    a.set(xlim=(0,150),ylim=(0,103),xlabel='Peak tip error (mm)',ylabel='Runs at or below (%)')
    a.axvline(20,lw=1,c=BAD,ls=':')
    a.legend(loc='lower right',fontsize=10)
    head(b,'B.  Does a face test transfer?')
    u=csv('clusters/holdout').query('method=="side"')
    y=np.arange(5)
    for j,(_,v) in enumerate(u.iterrows()):
        col=LH if v.ci_high_mm<0 else BAD if v.ci_low_mm>0 else MUTED
        b.hlines(j,v.ci_low_mm,v.ci_high_mm,lw=2.1,color=col)
        b.scatter(v.median_delta_mm,j,c=col,s=47,zorder=3)
    b.axvline(0,ls='--',lw=1,c=MUTED)
    b.set(xlim=(-27,16),ylim=(4.5,-.5),yticks=y,yticklabels=['South','Diagonal','Moving','Two','All'],xlabel='Median paired change from 3σ (mm)')
    save(f,'gate-transfer')
if __name__=='__main__':render()
