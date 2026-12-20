from plates import *
def main():
    quiet=csv('passive/quiet')
    a=csv('passive/quiet-slots').query("key=='empty' and split=='test' and eligible")
    fig,(left,right)=two(w=(1.1,1),h=4.05)
    head(left,'A.  A changing background')
    for field,col,label in [('residual',BAD,'Residual power'),('decorrelation',IR,'Channel change')]:
        t=quiet.query("key=='empty' and metric==@field").threshold.iloc[0]
        y=a[field].to_numpy()
        x=(a.sec.to_numpy()+1)/60
        smooth=pd.Series(y/t).rolling(60,min_periods=10).median().values
        left.plot(x,smooth,c=col,label=label,lw=1.8)
    left.axhline(1,color=INK,lw=1.1,ls=':')
    left.annotate('Threshold',(9,1.012),color=INK,fontsize=10)
    left.set(xlim=(8,53),xticks=[10,20,30,40,50],ylim=(.56,1.22),yticks=[.6,.7,.8,.9,1,1.1],
             xlabel='Time in the empty recording (min)',ylabel='Score / calibration threshold')
    left.legend(loc='upper center',ncol=2,handlelength=1.15,fontsize=11,columnspacing=1.15)
    head(right,'B.  Which target is present?')
    p=csv('passive/persistence').query("metric=='decorrelation'")
    order=['empty','still','sw','nw','walk','circle','robot']
    labels=['Empty','Standing','Route SW','Route NW','Walk','Circle','Robot']
    for k,name,color in [(1,'One window',IR),(2,'Two in a row',UWB)]:
        h=p[p.consecutive==k].set_index('key').loc[order]
        right.barh(np.arange(len(h))+.17*(k*2-3),h.fraction*100,height=.33,color=color,label=name)
    right.set(yticks=np.arange(len(labels)),yticklabels=labels,xticks=[0,20,40,60,80,100],xlim=(0,103),
         ylim=(6.63,-1.8),xlabel='Time triggering a motion signal (%)')
    right.grid(False)
    right.legend(loc='upper center',ncol=2,handlelength=1.2,fontsize=11,columnspacing=1.)
    save(fig,'passive-empty')
    fig,(left,right)=two(w=(1,1),h=3.94)
    head(left,'A.  Equal 60-second calibrations')
    data=csv('passive/background-tracks')
    for tag,col,lab,style in [('empty_early',BAD,'Empty, early','-'),('empty_late',IMU,'Empty, late','--'),
          ('nw',UWB,'Other walk','-'),('onset',IR,'First minute','--'),('rolling',LH,'Recent minute','-')]:
        f=np.sort(data[data.tag==tag].err)
        left.step(f,np.arange(1,len(f)+1)/len(f)*100,color=col,where='post',lw=1.7,label=lab,ls=style)
    left.set(xlim=(0,6.8),ylim=(0,104),xticks=[0,1,2,3,4,5,6],yticks=[0,25,50,75,95],xlabel='Planar error at deadline (m)',ylabel='Fraction at or below (%)')
    left.legend(loc='lower right',fontsize=10.5)
    head(right,'B.  The false positions of an empty room')
    q=csv('passive/quiet-slots').query("key=='empty' and split=='test' and all_tx")
    h=right.hexbin(q.ungated_x,q.ungated_y,gridsize=35,cmap='Blues',mincnt=1,bins='log',linewidths=.1)
    right.set(aspect='equal',xlabel='X (m)',ylabel='Y (m)',xticks=[-2,0,2,4],yticks=[0,2,4,6])
    right.grid(False)
    cb=fig.colorbar(h,ax=right,shrink=.84,aspect=20,pad=.04)
    cb.outline.set_visible(False);cb.set_label('Seconds per cell')
    save(fig,'passive-background')
if __name__=='__main__':main()
