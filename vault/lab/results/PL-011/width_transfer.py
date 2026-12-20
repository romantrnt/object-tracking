"""Image width against motion, then against measured square sides on released stereo frames."""
from codes_plot import *
from common import dump,sha,RUN
from grid_scores import calibration,geometry,stereo_matrix
import shutil
inputs={}
def csv(k,f):
    path=result(k)/f
    inputs[k+'/'+f]=sha(path)
    return pd.read_csv(path)
def frame_compare():
    cal,T=calibration()
    pairs=csv('YG-001','matched.csv')
    rng=np.random.default_rng(562931)
    views=[];summary=[]
    fig=plt.figure(figsize=(11.35,6.59))
    fig.text(.045,.96,'09     /     CAMERA VALIDATION    ·    GV-006  +  YG-001',fontsize=11.7,color=MUTED,va='top')
    fig.text(.045,.888,'Does the same square keep its size?',size=23.4,va='top')
    fig.text(.045,.797,'Matched stereo detections. Each dot averages the change in absolute side error across one frame.',size=13.1,color=MUTED)
    for i,(s,n,title) in enumerate([('cam3',337,'Camera calibration'),('imu4',879,'Inertial calibration')]):
        def pull(k,m):
            d=csv(k,s+'-fits.csv.gz')
            kk,x,y=stereo_matrix(d[(d.method==m)&d.solved])
            g=geometry(cal,T,x,y)
            return pd.Series(g['side_mae_mm'],index=kk)[g['positive']]
        a=pull('GV-006','photo');b=pull('YG-001','iso')
        z=pd.concat([a.rename('fixed'),b.rename('free')],axis=1,join='inner')
        z['d']=z.free-z.fixed
        f=z.groupby(level=0).agg(fixed=('fixed','mean'),free=('free','mean'),d=('d','mean'),count=('d','size')).reindex(range(n))
        ref=pairs.query("sequence==@s and method=='iso' and reference=='photo'").iloc[0]
        assert f['count'].sum()==ref.same and (f.d<0).sum()==ref.side_mae_mm_better and np.isclose(f.d.median(),ref.side_mae_mm_d)
        f['sequence']=s;f.index.name='frame';views.append(f.reset_index())
        # Consecutive chunks with gaps retained. Within-record sensitivity, not a population CI.
        for group in (10,30,60):
            starts=rng.integers(n,size=(2048,(n+group-1)//group))
            idx=((starts[...,None]+np.arange(group))%n).reshape(2048,-1)[:,:n]
            med=np.nanmedian(f.d.to_numpy()[idx],axis=1)
            lo,hi=np.nanquantile(med,[.025,.975])
            summary.append(dict(sequence=s,n=n,matched=len(z),frames=f.d.count(),improved=(f.d<0).sum(),median_mm=f.d.median(),
                block=group,p025=lo,p975=hi,missing=int(np.isnan(med).sum())))
        print(s,summary[-2])
        ax=fig.add_axes([.101+i*.478,.253,.369,.395])
        ax.set_title(title+'   /   '+s,loc='left',fontsize=15.6,pad=18)
        ax.tick_params(axis='y',pad=5)
        ax.set_xlim(-3,n+2)
        ax.set_ylim(-.34,.34)
        ax.set_yticks([-.3,-.2,-.1,0,.1,.2,.3])
        if not i:ax.set_ylabel('Fitted − fixed  (mm)',labelpad=6)
        ax.axhline(0,color=MUTED,lw=.95)
        ax.axhline(f.d.median(),color=UWB,lw=1.15,ls=(0,(4,3)))
        for sign,c in [(-1,LH),(1,BAD)]:
            t=f[sign*f.d>=0]
            ax.scatter(t.index,t.d.clip(-.34,.34),s=9,c=c,edgecolor='none',alpha=.78,clip_on=False)
            q=t[abs(t.d)>.34]
            ax.scatter(q.index,[sign*.34]*len(q),marker='v' if sign<0 else '^',c=c,s=24,clip_on=False)
        ax.set_xlabel('Stereo frame   /   %d of %d paired'%(f.d.count(),n),labelpad=6)
        ax.text(0,-.399,'Improved on %d frames    ·    median %+.3f mm'%((f.d<0).sum(),f.d.median()),size=12.1,color=UWB,transform=ax.transAxes)
    fig.text(.045,.046,'TUM VI   ·   Schubert et al., IROS 2018   ·   CC BY 4.0   ·   Triangles mark values outside the scale. Blank spans have no match.',size=11.6,color=MUTED)
    save(fig,'square-change')
    pd.concat(views,ignore_index=True).to_csv(RUN/'frames.csv',index=False)
    pd.DataFrame(summary).to_csv(RUN/'blocks.csv',index=False)
def service():
    cases=[('room','Room lighting'),('soft','Defocus'),('drag','Long exposure'),('late','Clock offset'),('hold','New images')]
    fig=plt.figure(figsize=(11.35,6.58))
    fig.text(.045,.96,'08     /     DELIVERED POSE    ·    XE-003  +  XE-004',fontsize=11.7,color=MUTED,va='top')
    fig.text(.045,.888,'Defocus and motion need different corrections',size=23.4,va='top')
    fig.text(.045,.8,'Every row includes 51,136 display requests. Colour separates correct, wrong and withheld outputs.',size=13.2,color=MUTED)
    frames={a:csv('XE-00'+a,'counts.csv') for a in '34'}
    for j,(cost,title) in enumerate([('fixed','Matched   /   10 ms'),('parallel','Recorded   /   two readers')]):
        ax=fig.add_axes([.233+j*.406,.214,.272,.474])
        ax.set_xlim(0,51136);ax.set_ylim(-.63,9.65)
        ax.set_title(title,loc='left',pad=13,fontsize=15)
        ax.text(1.25,1.071,'Wrong',color=BAD,size=12.2,transform=ax.transAxes,ha='right')
        ax.set_xticks([0,12784,25568,38352,51136],['0','25','50','75','100%'])
        ax.set_yticks([8.5,6.5,4.5,2.5,.5],[n if j==0 else '' for s,n in cases])
        ax.tick_params(axis='y',pad=12,labelsize=12.5)
        ax.grid(False)
        for k,(s,n) in enumerate(cases):
            c=frames['4' if s=='hold' else '3']
            for i,m in enumerate(('photo','iso')):
                name='-'.join(['room' if s=='hold' else s,m,cost,'dual-clear-both'])
                b=c[(c.plan==name)&(c.rule=='current')]
                assert len(b)==2 and b.present.sum()==51136
                y=9-2*k-i*.78
                left=0
                for fld,col in [('good',LH),('wrong',BAD),('withheld',RULE)]:
                    val=b[fld].sum()
                    ax.barh(y,val,left=left,height=.6,color=col,linewidth=0)
                    left+=val
                ax.text(63800,y,f'{b.wrong.sum():,}',color=BAD if b.wrong.sum() else MUTED,ha='right',size=12.3,va='center')
    fig.text(.045,.102,'Upper bar    fixed 0.68 px                 Lower bar    fitted width                 Green    correct                 Red    wrong                 Grey    withheld',size=12.15)
    fig.text(.045,.045,'Synthetic stereo and sweep poses   ·   No optical blackout   ·   32 noise draws share one image series   ·   +10 ms display prediction',size=11.6,color=MUTED)
    save(fig,'width-transfer')
def main():
    RUN.mkdir(exist_ok=False,parents=True)
    frame_compare();service()
    dump(RUN/'inputs.json',dict(tables=inputs,seed=562931,replicates=2048,scope='Circular blocks of 10, 30 or 60 consecutive frames. One recording per condition.'))
    shutil.copyfile(__file__,RUN/'width_transfer.py')
    dump(RUN/'manifest.json',{str(f.relative_to(RUN)):sha(f) for f in sorted(RUN.rglob('*')) if f.is_file()})
if __name__=='__main__':main()
