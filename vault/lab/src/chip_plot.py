from plates import *
def main():
    a=csv('wifi/air-calibration')
    b=csv('wifi/c3-clips')
    fig,(left,right)=two((1.1,1),4.65)
    head(left,'A.  Empty seconds marked as motion')
    d=a[a.method=='tree'].pivot(index=['train','target'],columns='condition',values='fpr').sort_values('source')
    y=np.arange(len(d))
    left.grid(False);left.grid(axis='x')
    left.hlines(y,100*d.local,100*d.source,color=MUTED,lw=.95)
    for tag,c,label,m in [('source',BAD,'Source only','o'),('local',IR,'Target empty, 120 s','D')]:
        left.scatter(100*d[tag],y,color=c,s=30,zorder=3,label=label,marker=m)
    left.set(yticks=y,yticklabels=[' → '.join(k) for k in d.index],ylim=(-.6,12.6),xlim=(-3,101),
             xticks=range(0,101,20),xlabel='False positives  /  valid empty seconds (%)')
    left.legend(loc='upper left',fontsize=10.3,ncol=2,handlelength=1.3,columnspacing=1.)
    head(right,'B.  Another chip, another task')
    group=['LB','LP','NB','NP']
    z=b.groupby(['train','site']).tree_on.mean().unstack('site').loc[group]*100
    right.grid(False)
    for i,tag in enumerate(group):
        for j,v in enumerate(z.loc[tag]):
            right.add_patch(Rectangle((j-.48,i-.48),.96,.96,color=UWB,alpha=.04+.48*v/100,lw=0))
            right.text(j,i,f'{v:.1f}',ha='center',va='center')
    right.set(xticks=range(4),xticklabels=['Corridor','Office','Meeting','Lab'],yticks=range(4),yticklabels=group,
              xlabel='ESP32-C3 site  /  time marked (%)',ylabel='ESP32-S3 training link',xlim=(-.52,3.52),ylim=(3.6,-.6))
    save(fig,'air-thresholds')
if __name__=='__main__':main()
