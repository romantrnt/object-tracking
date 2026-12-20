from plates import *
def draw():
    u=csv('mixture/summary')
    f,(a,b)=two(w=(1,1),h=4.6)
    head(a,'A.  A positive shift on an unknown group')
    head(b,'B.  Truth inside the 95% ellipsoid')
    y=np.arange(6)
    for ax,key,scale in [(a,'median_mm',1),(b,'ellipsoid95',100)]:
        vals=[]
        for k,c,marker,label in [('soft',IR,'o','Cauchy'),('mixture',UWB,'D','Mixture'),('flat',IMU,'^','Mean only')]:
            z=u[u.method==k]
            X=z[key].values*scale
            ax.scatter(X,y,c=c,s=46,marker=marker,label=label,zorder=3)
            vals.append(X)
        ax.hlines(y,np.min(vals,0),np.max(vals,0),color=RULE,lw=2)
        ax.set(ylim=(5.6,-1.25),yticks=y,yticklabels=['Clear','Moving','Scattered','All','Two','± shift'])
        ax.legend(loc='upper center',ncol=3,columnspacing=.77,fontsize=10.3,handletextpad=.18)
    a.set(xlim=(14,102),xlabel='Median peak tip error (mm)')
    a.axvline(20,ls='--',color=BAD,lw=.95)
    b.set(xlim=(14,102),xlabel='Coverage at the last gap sample (%)')
    b.axvline(95,ls='--',color=MUTED,lw=.95)
    save(f,'mixture-prior')
if __name__=='__main__':draw()
