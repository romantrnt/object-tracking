from plates import *
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MultipleLocator
import warnings
def figures():
    s=csv('tdoa/materials')
    names=['cardboard','foam','plastic','wooden-cabinet','wooden-shelf','metal']
    f,(a,b)=two(w=(1,1),h=4.7)
    head(a,'A.  Obstruct one path')
    y=np.arange(6)
    for k,d,c,m,l in [('anTag',-.12,UWB,'o','To tag'),('anAn',.12,IMU,'s','Between anchors')]:
        q=s[s.path==k].set_index('material').loc[names]
        a.hlines(y+d,q.min_mm,q.max_mm,color=c,lw=1.3)
        a.scatter(q.med_mm,y+d,c=c,marker=m,s=40,label=l,zorder=3)
    a.axvline(0,lw=.9,ls='--',c=MUTED)
    a.set(ylim=(5.55,-1.43),yticks=y,yticklabels=['Cardboard','Foam','Plastic','Cabinet','Shelf','Metal'],xlabel='Signed difference residual (mm)',xlim=(-625,70))
    a.legend(loc='upper left',ncol=2,handletextpad=.25,fontsize=11,columnspacing=.7)
    head(b,'B.  Moving target, eight anchors')
    s=csv('tdoa/conditions')
    for k,d,c,m,l in [(2,-.12,UWB,'o','TDOA 2'),(3,.12,IR,'D','TDOA 3')]:
        u=s[(s['mode']==k)&(s.trial<=6)]
        b.hlines(y+d,0,u.p95_mm,lw=1.4,color=c)
        b.scatter(u.p95_mm,y+d,color=c,s=41,label=l,marker=m,zorder=3)
    b.set(ylim=(5.55,-1.43),yticks=y,yticklabels=['1   Clear','2   Wood','3   Metal','4   Both','5   Moving','6   Moving'],
        xlim=(0,1750),xticks=[0,500,1000,1500],xticklabels=['0','500','1,000','1,500'],xlabel='Median of flight P95 values (mm)')
    b.legend(loc='upper center',ncol=2,fontsize=10.6,handletextpad=.2)
    save(f,'difference-sign')
    f,(a,b)=two(w=(1.32,1),h=4.5)
    k='const4-trial6-tdoa2-traj1'
    h=array('tdoa/series/'+k)
    head(a,'A.  Where the radio disagrees')
    dt=h['t']
    q=pd.DataFrame(dict(t=dt,i=h['i'],j=h['j'],e=1e3*h['residual_m']))
    q=q[(q.j==(q.i+1)%8)&(q.t<125)].copy()
    q['interval']=np.floor(q.t*2).astype(int)
    v=q.groupby(['i','interval']).e.median().unstack().reindex(index=range(8),columns=range(250))
    cmap=LinearSegmentedColormap.from_list('signed',['#b23c28','#e3a383','#f4f3ee','#b19aca','#543682'])
    cmap.set_bad('#353f50')
    mesh=a.imshow(v.values,extent=[0,125,7.5,-.5],cmap=cmap,aspect='auto',interpolation='nearest',vmin=-700,vmax=700)
    a.set(yticks=range(8),yticklabels=[f'{j} → {(j+1)%8}' for j in range(8)],xticks=np.arange(0,126,25),xlabel='Onboard time (s)')
    a.grid(False)
    cbar=f.colorbar(mesh,ax=a,orientation='horizontal',shrink=.85,pad=.12,ticks=[-700,-350,0,350,700],extend='both')
    cbar.set_label('Median over 0.5 s (mm)')
    cbar.outline.set_visible(False)
    head(b,'B.  The same flight from above')
    d=pd.read_csv(RUN/'tdoa/two-starts.csv.gz')
    z=d[(d.key==k)&d.release&d.ref]
    b.scatter(z.tag_x,z.tag_y,color=UWB,s=6,alpha=.48,label='Radio')
    b.scatter(z.ref_x,z.ref_y,s=5,c=IR,label='Reference')
    b.set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',xlim=(-3.6,3.6),ylim=(-3.6,3.6))
    b.legend(loc='upper center',ncol=2,handletextpad=.15,fontsize=10.4,markerscale=2)
    save(f,'difference-flight')
    f,(a,b)=two(w=(1,1),h=4.45)
    head(a,'A.  A complete circuit can still drift')
    t=csv('tdoa/refined-closure')
    u=t[t.trial!='all']
    for j,method,c,m,l in [(0,'issued',MUTED,'o','All fits'),(1,'gated',UWB,'D','Closure gate')]:
        q=u[u.policy==method]
        a.scatter(q.trial.astype(int),q.p95_mm,marker=m,s=48,c=c,label=l,zorder=3)
    a.set(xticks=np.arange(1,8),ylim=(0,2100),yticks=[0,500,1000,1500,2000],
        yticklabels=['0','500','1,000','1,500','2,000'],xlabel='TDOA 2 trial number',ylabel='P95 tag position error (mm)')
    a.legend(loc='upper center',ncol=2,fontsize=10.4)
    head(b,'B.  Keep the missing time visible')
    q=csv('tdoa/dual-summary')
    q=q[(q.trial!='all')&(q.policy=='plain')]
    for val,c,l in [(q.published,RULE,'Output'),(q.verifiable,IR,'Scored'),(q.verifiable-q.above100,UWB,'≤ 100 mm')]:
        b.bar(q.trial.astype(int),val/q.requested*100,color=c,width=.67,label=l)
    b.set(xlabel='Trial number, available modes',ylabel='Requested slots (%)',ylim=(0,116),xticks=range(1,8))
    b.legend(loc='upper center',ncol=3,fontsize=9.6,columnspacing=.6,handlelength=1.2,handletextpad=.3)
    save(f,'difference-cycle')
if __name__=='__main__':figures()
