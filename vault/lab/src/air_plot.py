"""Evidence from public data, kept separate from simulated tool pose."""
from plates import *
def main():
    x=csv('wifi/links').query('width_s==1')
    a=csv('wifi/decisions').query("width_s==1 & train=='NB' & group=='NP' & source=='b1'").copy()
    fig,(left,right)=two(w=(1.2,1),h=4.1)
    head(left,'A.  A quiet room, a different antenna')
    th=x.query("train=='NB' & target=='NP' & method=='tree'").threshold.item()
    left.axhline(th,color=IMU,lw=1.6,ls='--',label='Decision level')
    left.plot(a.time_s,a.tree_raw,color=UWB,lw=1.35,label='Tree vote')
    hit=a[a.tree_on==1]
    left.scatter(hit.time_s,hit.tree_raw,s=9,c=BAD,zorder=4,label=f'{len(hit)} false alarms (s)')
    left.set(xlim=(a.time_s.min()-1,a.time_s.max()+1),ylim=(-.015,1.24),yticks=[0,.25,.5,.75,1],xlabel='Time in empty recording (s)',ylabel='Motion score')
    left.legend(loc='upper left',ncol=2,columnspacing=1.,handlelength=1.3,fontsize=10.9)
    head(right,'B.  Transfer between links')
    grp=['LB','LP','NB','NP']
    for i,m in enumerate(['ratio','tree']):
        t=x[x.method==m].pivot(index='train',columns='target',values='ba').loc[grp,grp]
        for u,j in enumerate(grp):
            for v,k in enumerate(grp):
                xx=i*4.8+v
                s=t.loc[j,k]
                col=IR if not i else UWB
                right.add_patch(Rectangle((xx-.48,u-.47),.96,.94,color=col,alpha=.06+.25*(s-.5)*2,lw=0))
                right.text(xx,u,f'{100*s:.0f}',ha='center',va='center',fontsize=11.8)
        right.text(i*4.8+1.5,-.87,['Lag ratio','Tree vote'][i],ha='center',va='center',color=col)
    right.grid(False)
    right.set(xlim=(-.6,8.4),ylim=(3.6,-1.25),xticks=list(range(4))+list(np.arange(4)+4.8),xticklabels=grp*2,yticks=range(4),yticklabels=grp,
              xlabel='Test link  /  balanced accuracy (%)',ylabel='Training link')
    save(fig,'air-links')
    fig,(left,right)=two(h=3.95)
    head(left,'A.  Seven activity codes')
    f=csv('wifi/transfer')
    names=['repetition','person','site','joint']
    for i,(m,c,t) in enumerate([('level',MUTED,'Mean channel'),('change',IR,'Channel dynamics')]):
        q=f[f.model==m].set_index('split').loc[names]
        y=np.arange(4)+.09*(1-2*i)
        left.hlines(y,100*q.lo,100*q.hi,color=c,lw=2)
        left.scatter(100*q.equal_cell,y,color=c,label=t,s=37,zorder=3)
    left.grid(False);left.grid(axis='x')
    left.axvline(100/7,color=IMU,ls=':',lw=1.2)
    left.set(xlim=(0,100),ylim=(3.85,-.45),xticks=[0,20,40,60,80,100],xlabel='Correct codes (%)',yticks=range(4),yticklabels=['Repeat','Person','Site','Both'])
    left.legend(loc='lower right',ncol=2,fontsize=10.3,columnspacing=.55,handlelength=1.2)
    head(right,'B.  New site and new participant')
    u=csv('wifi/transfer-cells').query("split=='joint'")
    for i,row in enumerate(['Corridor','Office','Meeting room','Lab']):
        v=u[u.site==i+1]
        right.scatter(v.change*100,i+.15*np.linspace(-1,1,len(v)),s=35,fc='none',edgecolors=IR,lw=1.1)
        right.plot(v.change.mean()*100,i,marker='D',ms=6.,color=INK)
    right.grid(False);right.grid(axis='x')
    right.axvline(100/7,color=IMU,ls=':',lw=1.2,label='Uniform guess')
    right.scatter([],[],s=35,fc='none',edgecolors=IR,label='One person')
    right.plot([],[],marker='D',ms=6.,color=INK,ls='none',label='Mean')
    right.set(xlim=(0,100),ylim=(3.85,-.45),xticks=[0,20,40,60,80,100],xlabel='Correct codes using dynamics (%)',yticks=range(4),yticklabels=['Corridor','Office','Meeting room','Lab'])
    right.legend(loc='lower center',ncol=3,fontsize=10.2,columnspacing=.7,handlelength=1.3)
    save(fig,'air-trials')
if __name__=='__main__':main()
