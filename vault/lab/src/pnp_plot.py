from plates import *
def draw():
    q=csv('pnp/leverage-summary')
    order=['repeat2','repeat3','repeat6','vertical','diagonal','across','grip4','grip2']
    labels=['N3 twice','N4 twice','N7 twice','N3 + N7','N4 + N7','N3 + N4','Grip, 4 views','Grip, 2 views *']
    fig,(a,b)=two(w=(.86,1.12),h=4.7)
    y=np.arange(len(order))
    f=q[q.cal=='fitted'].set_index('layout').loc[order]
    head(a,'A.  Image residual')
    head(b,'B.  Tip error')
    a.hlines(y,0,f.pixel95,lw=1.5,color=IR)
    a.scatter(f.pixel95,y,s=41,c=IR)
    a.set(yticks=y,yticklabels=labels,xlim=(0,.32),ylim=(len(y)-.5,-1.35),xlabel='P95 of RMS (px)')
    b.set_xscale('log')
    b.axvline(20,ymax=.90,color=BAD,lw=1,ls='--')
    b.text(21.5,7.27,'20',c=BAD,fontsize=10.2)
    for cal,m,c,label in [('fitted','o',IR,'Fitted'),('shifted','D',BAD,'All +30 mm')]:
        x=q[q.cal==cal].set_index('layout').loc[order].tip95_mm
        b.scatter(x,y,s=39,marker=m,edgecolors=c,label=label,zorder=3,facecolors='none' if cal=='shifted' else c)
    b.set(yticks=y,yticklabels=[],xlim=(1.25,700),ylim=(len(y)-.5,-1.35),xticks=[2,5,10,30,100,300],xticklabels=[2,5,10,30,100,300],xlabel='P95 (mm, logarithmic scale)')
    b.legend(loc='upper left',bbox_to_anchor=(0,1.04),ncol=2,handletextpad=.3,fontsize=11)
    save(fig,'pixel-depth')
    df=pd.read_csv(RUN/'pnp/frames.csv.gz')
    f=df[(df.phase=='fault')&(df.method=='vvs')&(df.case=='clean')]
    fig,(a,b)=two(w=(1,1),h=4.4)
    head(a,'A.  A small residual can hide depth')
    for j,c in [(2,IR),(3,TEAL),(6,UWB),(7,IMU),(8,BAD)]:
        v=f[f.camera==j]
        a.scatter(v.rms_px,v.tip_mm,c=c,s=10,alpha=.83,label='N'+str(j+1))
    a.axhline(20,color=BAD,ls='--',lw=1)
    a.set(xlabel='Reprojection RMS (px)',ylabel='Tip error (mm)',yscale='log',yticks=[1,5,20,100,500],yticklabels=['1','5','20','100','500'],ylim=(.18,3500))
    a.legend(ncol=5,fontsize=10.4,handletextpad=.04,columnspacing=.3,loc='upper center',markerscale=1.65)
    head(b,'B.  Which results reach the user?')
    tab=csv('pnp/results')
    z=tab[(tab.phase=='fault')&(tab.method=='vvs')]
    rows=[('clean','three'),('uniform','three'),('closest','three'),('clean','tight'),('uniform','tight'),('closest','tight')]
    s=z.set_index(['case','guard']).loc[rows]
    y=[0,1,2,3.65,4.65,5.65]
    b.barh(y,s.eligible,color=RULE,height=.6,label='Withheld')
    b.barh(y,s.issued,color=BAD,height=.6,label='> 20 mm')
    b.barh(y,s.ok_tip,color=IR,height=.6,label='≤ 20 mm')
    b.set(yticks=y,yticklabels=['Clean','Random','Nearest']*2,xlim=(0,465),xticks=[0,100,200,300,400],ylim=(6.3,-2.22),xlabel='Eligible camera frames')
    b.text(455,-.55,'3 px',ha='right',fontsize=11)
    b.text(455,3.1,'0.55 px',ha='right',fontsize=11)
    b.legend(ncol=3,loc='upper center',fontsize=10,handlelength=1.1,columnspacing=.7,handletextpad=.3)
    save(fig,'pose-screen')
if __name__=='__main__':draw()
