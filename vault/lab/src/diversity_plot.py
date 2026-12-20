from plates import *
def run():
    fig,(a,b)=two(w=(1,1.04),h=4.25)
    head(a,'A.  Same pose budget')
    d=array('diversity/pose-series')
    for key,color,label,style in [('same_loss',BAD,'Joint loss','-'),('staggered',LH,'Staggered','-'),('one25',IR,'Single 25 Hz','--')]:
        x=d[key+'_timing'][:,0]/1000
        y=np.median(d[key+'_tip'],axis=1)
        a.plot(x,y,color=color,label=label,ls=style,lw=1.65)
    a.axvspan(1.5,2.5,color=TINT,zorder=-3)
    a.set(xlabel='Time (s)',ylabel='Median tip error (mm)',xlim=(1.5,3.5),xticks=[1.5,2,2.5,3,3.5],ylim=(0,23))
    a.axhline(20,color=BAD,lw=1.05,ls=':')
    a.legend(loc='upper right',fontsize=10.7,bbox_to_anchor=(1,.89))
    head(b,'B.  Screen and fixed stations')
    q=csv('diversity/scalar-trials').query('condition=="screen"').set_index('plan').loc[['two_bearings','three_bearings','hybrid','six_ranges']]
    y=np.arange(len(q))
    good=q.pass_20*100/6144
    present=100-q.missing*100/6144
    b.barh(y,good,color=IR,height=.46,label='Within 20 mm')
    b.barh(y,present-good,color=IMU,height=.46,left=good,label='Miss')
    b.barh(y,100-present,color=RULE,height=.46,left=present,label='Unavailable')
    for i,(v,n) in enumerate(zip(good,q.pass_20)):
        b.text(.4,i-.32,f'{int(n):,} / 6,144',fontsize=10.7,color=INK,va='bottom')
    b.set(yticks=y,yticklabels=['2 bearings','3 bearings','2 + 2','6 ranges'],xlabel='Requested points (%)',xlim=(0,100),ylim=(3.6,-1.42))
    b.legend(fontsize=9.7,loc='upper center',ncol=3,columnspacing=.65,handlelength=1.05)
    save(fig,'diversity')
if __name__=='__main__':run()
