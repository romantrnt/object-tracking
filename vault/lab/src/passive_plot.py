"""Diagnose a single extreme planar estimate in the measured human route."""
from passive import *
from plates import *
from matplotlib.colors import LinearSegmentedColormap
def inputs():
    f=csv('passive/paper-track')
    z=get(OUT/'paper.json')['plane']
    ids=['north','west','south','east']
    roots=np.stack([f[k+'_radius'].values*np.exp(1j*f[k+'_phase'].values) for k in ids],-1)
    return f,z,ids,observed(roots)
def main():
    f,z,ids,u=inputs()
    idx=f.published_model_mean.idxmax()
    row=f.loc[idx]
    ref=f[['x','y']].values
    test=f[['published_model_x','published_model_y']].values
    h=u[idx]
    opt=test[idx]
    points=np.vstack([ref[idx],opt])
    direction=steering(np.c_[points,np.full(2,z)])
    angle=lambda y:np.degrees(np.arctan2(y[...,1],y[...,0]))
    ablated=solve((1-np.eye(4)[:,:,None])*h,z,True)
    ed=norm(ablated-ref[idx])
    d=pd.DataFrame(dict(array=ids,measured_deg=angle(h),weight=norm(h),reference_deg=angle(direction[0]),
        estimate_deg=angle(direction[1]),score_reference=(h*direction[0]).sum(-1),
        score_estimate=(h*direction[1]).sum(-1),omit_x=ablated[:,0],omit_y=ablated[:,1],without_m=ed))
    print('group',idx,'maximum',row.published_model_mean,'m')
    print(d.round(4).to_string(index=False))
    d.to_csv(OUT/'extreme.csv',float_format='%.12g',index=False)
    # A local azimuth goes undefined on the line along a receiver's up axis.
    align=A[:,:2]+(z-A[:,2:])*DY[:,:2]/DY[:,2:]
    dx=norm(opt-align)
    print('distance to local zero',dx)
    # Use four-way jackknife spread only after estimation. No truth in candidate selection.
    cuts=np.stack([solve(u*(np.arange(4)!=k)[None,:,None],z,False) for k in range(4)],1)
    spread=norm(cuts-test[:,None,:]).max(1)
    index=np.argsort(spread,kind='stable')
    g=[]
    for frac in [1,.99,.95,.9,.75,.5]:
        keep=index[:int(np.ceil(frac*len(index)))]
        g.append(dict(coverage=len(keep)/len(index),cutoff=spread[keep].max(),
            **summary(norm(test[keep]-ref[keep]))))
    gate=pd.DataFrame(g)
    gate.to_csv(OUT/'jackknife.csv',index=False,float_format='%.12g')
    print(gate.round(4).to_string(index=False))
    print('worst case rank (largest=1)',1+(spread>spread[idx]).sum())
    print('median terminal age and displacement',np.median(f.last_s-f.mean_s),np.median(norm(ref-f[['end_x','end_y']].values)))
    fig,(a,b)=two(w=(1.04,1),h=4.28)
    head(a,'A.  Which instant does a window describe?')
    for label,t,c in [('Mean of packets',f.published_model_mean,IR),('Last packet',f.published_model_last,IMU)]:
        a.step(np.sort(t),100*np.arange(1,len(t)+1)/len(t),where='post',label=label,color=c)
        a.scatter([t.quantile(.95)],[95],s=29,color=c,edgecolor='#ffffff',lw=.7,zorder=5)
    a.axvline(.02,color=BAD,ls=':',lw=1.3)
    a.annotate('20 mm',(.023,70),(.045,78),color=BAD,fontsize=11)
    a.set(xlim=(0,1.48),ylim=(0,103),xticks=[0,.25,.5,.75,1,1.25],yticks=[0,25,50,75,95],
         xlabel='Planar error (m)',ylabel='Windows at or below (%)')
    a.legend(loc='lower right')
    head(b,'B.  A six-metre miss at 266.9 s')
    X,Y=np.meshgrid(np.linspace(-3.35,5.2,390),np.linspace(-.25,7.4,345))
    scores=(steering(np.stack([X,Y,np.full_like(X,z)],-1))*h).sum((-1,-2))
    cmap=LinearSegmentedColormap.from_list('blue',['#f6f6f3','#d1e5f1','#75b3ce','#23628c'])
    b.contourf(X,Y,scores,levels=np.linspace(scores.min(),scores.max(),16),cmap=cmap)
    b.grid(False)
    b.set(aspect='equal',xlabel='X (m)',ylabel='Y (m)',xticks=np.arange(-2,6,2),yticks=[0,2,4,6])
    b.scatter(*A[:,:2].T,marker='s',facecolor='white',edgecolor='#181b1d',lw=1.2,s=36,zorder=4)
    b.plot(*points.T,c='#92261e',lw=1.4,ls='--')
    b.scatter(*points[0],c='#19598b',edgecolor='white',s=58,zorder=5)
    b.scatter(*points[1],c='#b03724',marker='D',edgecolor='white',s=49,zorder=5)
    box=dict(facecolor='white',edgecolor='none',pad=1.7,alpha=.94)
    b.text(2.96,4.15,'Reference',ha='center',fontsize=11,color='#19598b',bbox=box)
    b.text(-1.85,4.15,'Estimate',ha='center',fontsize=11,color='#b03724',bbox=box)
    b.text(.64,2.89,'6.00 m',ha='center',fontsize=11,color='#92261e',bbox=box)
    save(fig,'passive-peak')
if __name__=='__main__':main()
