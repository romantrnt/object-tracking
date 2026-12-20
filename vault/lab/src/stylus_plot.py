from plates import *
def run():
    data=csv('stylus/comparison')
    recover=csv('stylus/recoveries')
    f,(a,b)=two(w=(1,1.12),h=4.4)
    head(a,'A.  At rest on the axis')
    y=np.arange(4)
    for k,v,label,c in [('jitter_mm',-.15,'Successive differences',LH),('spread_mm',.15,'Within capture',IR)]:
        a.barh(y+v,data[k],height=.245,color=c,label=label)
        for xi,yi in zip(data[k],y+v):
            a.text(xi+.028,yi,f'{xi:.3f}',va='center',ha='left',color=c,fontsize=10.3)
    a.legend(loc='upper right',fontsize=10.3)
    a.set(yticks=y,yticklabels=data.setup,xlim=(0,1.57),ylim=(3.55,-1.55),xlabel='Mean 3D dispersion (mm)')
    a.grid(False);a.grid(axis='x',alpha=.78)
    head(b,'B.  After the cover lifted')
    x=recover.trial.values
    d=recover[['X_m','Y_m','Z_m']].values*1000
    u=d[7]-d[0];u/=np.linalg.norm(u)
    g=(d-(d[0]+d[7])/2)@u
    b.axhspan(-20,20,color=TINT,zorder=-3)
    b.axhline(0,color=MUTED,ls=':',lw=.7)
    b.vlines(x,0,g,colors=RULE,lw=2.2)
    b.scatter(x,g,c=[BAD if i in (1,8) else LH for i in x],zorder=3,s=40)
    for k in [0,7]:
        b.text(x[k],g[k]+np.sign(g[k])*9,f'{g[k]:+.1f}',fontsize=11,ha='center',va='center',color=BAD)
    b.set(xlabel='Separate recovery trial',ylabel='Projection on the 1 → 8 axis (mm)',ylim=(-121,121),xlim=(.1,10.7),xticks=x,yticks=[-100,-50,-20,0,20,50,100])
    b.text(10.35,6,'±20 mm',color=INK,fontsize=10,ha='right')
    save(f,'return-spread')
    f,(a,b)=two(h=4.2)
    head(a,'A.  Same 60 reported poses')
    q=csv('stylus/captures')
    for j,s in enumerate(data.setup):
        vals=q[q.setup==s].lag1.to_numpy()
        vals=np.sort(vals)
        a.step(vals,(1+np.arange(len(vals)))/len(vals),where='post',lw=1.7,label=s,color=[IMU,UWB,LH,IR][j])
    a.set(xlim=(-.5,1.01),ylim=(0,1.02),xlabel='Adjacent-frame correlation',ylabel='Fraction of captures at or below')
    a.legend(loc='upper left',fontsize=10.7)
    head(b,'B.  A fitted scale changes sign')
    y=np.arange(4)
    b.hlines(y,data.slope_A,data.slope_B,color=RULE,linewidths=2.2)
    b.axvline(0,color=MUTED,lw=1,ls='--')
    for name,c,label,m in [('slope_A',LH,'Session A','o'),('slope_B',IR,'Session B','s'),('raw_slope_mm_per_m',IMU,'Pooled','x')]:
        b.scatter(data[name],y,marker=m,color=c,label=label,s=56,zorder=4)
    b.set(yticks=y,yticklabels=data.setup,ylim=(3.6,-1.1),xlim=(-3.1,13.3),xlabel='Error slope over 0.15–0.75 m (mm/m)')
    b.legend(ncol=3,loc='upper center',fontsize=10.1,handletextpad=.14,columnspacing=.55)
    save(f,'station-scale')
if __name__=='__main__':run()
