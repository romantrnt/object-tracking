"""First accepted samples after an interruption. All radio measurements here are synthetic ranges."""
from plates import *
def main():
    u=array('wifi/cue')
    x=csv('wifi/return-cue')
    q=csv('wifi/cue-delay')
    d=q.query("mode=='biased' & rule=='fresh80' & delay_ms==0").iloc[0]
    t=u['biased_t']-3500
    fig,(left,right)=two(w=(1,1.12),h=4.05)
    head(left,'A.  When wrong samples get through')
    window=(t>=-10)&(t<=120)
    valid=(u['biased_age']<=80)[:,None]&(u['biased_quality']<=20)
    left.axvspan(-15,0,color=MUTED,alpha=.12,lw=0)
    for j,(name,title,limit,c) in enumerate([('centre','Centre  /  20 mm',20,IR),('tip','Tip  /  20 mm',20,UWB),('forecast','Wall at +30 ms  /  50 mm',50,BAD)]):
        count=(valid&(u['biased_'+name]>limit)).sum(axis=1)[window]
        left.bar(t[window]+2.7*(j-1),count,width=2.25,color=c,label=title)
    left.set(xlim=(-10,116),ylim=(0,32),xticks=range(0,111,20),yticks=[0,8,16,24,32],xlabel='Time since optical path reopened (ms)',ylabel='Draws over threshold (of 32)')
    left.legend(loc='upper right',fontsize=10.7,handlelength=1.4)
    head(right,'B.  Same number of published samples')
    y=np.arange(5)
    names=['original','short','late','fast','slow']
    getx=lambda k:x[(x['mode']=='biased')&(x.method==k)].set_index('case').loc[names]
    h=getx('exact');p=getx('equal')
    assert (h.sent==p.sent).all()
    right.hlines(y,p.valid_bad,h.valid_bad,color=MUTED,lw=1.2)
    for a,label,c,m in [(h,'During loss',BAD,'o'),(p,'After return',IR,'D')]:
        right.scatter(a.valid_bad,y,color=c,marker=m,s=44,label=label,zorder=3)
        for i,v in enumerate(a.valid_bad):
            x0=v+(12 if m=='o' else -12)
            right.text(x0,i,f'{v}',color=c,ha='left' if m=='o' else 'right',va='center',fontsize=10.6)
    right.grid(False);right.grid(axis='x')
    right.set(ylim=(4.93,-.4),xlim=(-40,407),yticks=y,yticklabels=['Original','Short','Late','Fast','Slow'],xticks=range(0,401,100),
              xlabel='Published samples over any limit')
    right.legend(loc='lower center',ncol=2,handlelength=1.,fontsize=11)
    save(fig,'recovery-cue')
if __name__=='__main__':main()
