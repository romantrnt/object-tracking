"""Held-out targets and the price of a shared veto."""
from registration import *
from ink import *
from matplotlib.lines import Line2D
def registration():
    f=plt.figure(figsize=(11.6,5.7))
    f.text(.06,.927,'Where a small residual costs forty millimetres',size=22)
    f.text(.06,.854,'Predicted RMS error at Z = 1.5 m    /    Four controls per fit    ·    2 mm independent error per optical axis',size=13,color=MUTED)
    x,y=np.meshgrid(np.linspace(0,10,101),np.linspace(0,10,101))
    t=np.column_stack([x.ravel(),y.ravel(),np.full(x.size,1.5)])
    for j,(k,levels,col) in enumerate([('cluster',[5,10,20,30,40,50,60],IMU),('spread',[1.8,2,2.2,2.4],IR)]):
        a=f.add_axes([.068+j*.326,.215,.271,.51])
        a.grid(False);a.set_xlim(0,10);a.set_ylim(0,10);a.set_aspect('equal')
        a.set_xticks([0,5,10]);a.set_yticks([0,5,10])
        a.spines['left'].set_visible(True)
        a.set_title('A.   Compact, mm' if not j else 'B.   Distributed, mm',loc='left',size=15)
        a.set_xlabel('Room X (m)')
        if j==0:a.set_ylabel('Room Y (m)')
        p=SITES[k]
        q=theory(p,t).reshape(x.shape)
        curve=a.contour(x,y,q,levels=levels,colors=col,linewidths=1.12)
        if j==0:
            clicks=[(2,1),(3,2),(4,3),(6,4),(7,5),(8,6),(9,8)]
            # Choose a point on the diagonal for each contour.
            d=np.diag(q)
            manual=[tuple([x[0,np.argmin(abs(d-v))]]*2) for v in levels]
            manual[0]=(1.6,1.6)
        else:
            d=np.diag(q)[:51];manual=[tuple([x[0,np.argmin(abs(d-v))]]*2) for v in levels]
            manual[-1]=(8,9.65)
        a.clabel(curve,inline=True,fmt='%g',fontsize=10.8,manual=manual)
        a.scatter(*p[:,:2].T,marker='s',s=19,color=INK,zorder=5)
        h=TARGETS[TARGETS[:,2]==1.5]
        a.scatter(*h[:,:2].T,marker='+',s=51,lw=1.1,color=MUTED,zorder=5)
    ax=f.add_axes([.728,.25,.232,.46])
    ax.set_title('C.   RMS error, mm',size=15,loc='left',pad=24)
    df=pd.read_csv(table('GR-001')/'expected.csv')
    for j,(k,col,name) in enumerate([('cluster',IMU,'Compact'),('spread',IR,'Distributed')]):
        a=df[df.layout==k]
        vals=[a.fit_4096_mm.iloc[0],rms(a.target_4096_mm)]
        p=np.array([1,0])+(.121 if j==0 else -.121)
        ax.barh(p,vals,height=.204,color=col,label=name)
        for y,v in zip(p,vals):ax.text(v+.8,y,f'{v:.2f}',va='center',size=11.7,color=col)
    ax.set_ylim(-.45,1.48);ax.set_xlim(0,52);ax.set_xticks([0,20,40])
    ax.set_yticks([1,0],['Fit','Test']);ax.grid(False);ax.grid(axis='x',lw=.5)
    ax.legend(loc='upper right',fontsize=10.7)
    f.text(.063,.042,'Squares are controls in plan. Crosses mark nine of 27 test points. Each field has its own levels. C includes 4,096 independent fits.',size=11.3,color=MUTED)
    save(f,'room-controls')
def veto():
    f=plt.figure(figsize=(11.6,5.8))
    a=f.add_axes([.24,.242,.396,.489]);b=f.add_axes([.74,.242,.195,.489])
    f.text(.051,.922,'The cost of stopping both instruments',size=22)
    f.text(.051,.845,'Two tools in the room    /    64 synthetic runs    ·    10 ms forecast    ·    102,272 presentation opportunities',size=13,color=MUTED)
    data=pd.read_csv(table('GR-001')/'summary.csv').query("profile=='both' and layout=='ideal'").set_index('rule')
    group=['fresh','device-0','room-0','acquire-20','sd-7']
    labels=['Current at use','Perfect device cue','Perfect room cue','Wait another 20 ms','Tip uncertainty ≤ 7 mm']
    cols=[MUTED,IMU,BAD,IR,LH]
    for ax,field,name,lim in [(a,'lost_good','A.   Correct outputs removed',8800),(b,'wrong','B.   Errors left',26)]:
        for i,key in enumerate(group):
            y=4-i;z=data.loc[key,field]
            ax.barh(y,z,.43,color=cols[i])
            ax.text(z+lim*.033,y,format(z,','),va='center',color=cols[i],size=12)
            if z==0:ax.scatter(.004*lim,y,marker='|',color=cols[i],s=45,zorder=6)
        ax.set_xlim(0,lim);ax.set_ylim(-.6,4.6)
        ax.set_xticks([0,2000,4000,6000,8000] if ax==a else [0,10,20])
        ax.set_yticks(range(4,-1,-1),labels if ax==a else ['']*5)
        ax.grid(False);ax.grid(axis='x',lw=.55)
        ax.set_title(name,loc='left',size=15,pad=13)
    f.text(.05,.093,'Current at use retained 61,056 outputs. A wrong draw exceeds 20 mm at the centre or tip, or misses the wall target by over 50 mm.',size=11.6,color=MUTED)
    f.text(.05,.044,'GH-001   /   The extra wait and covariance test use local information only. Both require a correct room frame. No measured Wi-Fi or CPU times.',size=11.3,color=MUTED)
    save(f,'cue-pair')
if __name__=='__main__':registration();veto()
