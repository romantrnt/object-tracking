from plates import *
from common import norm
def main():
    a=csv('passive/fixed-nw')
    s=csv('passive/sequential-scores-nw')
    g=csv('passive/matched-nw')
    d=s.query("key=='walk'").copy()
    d['good']=100*d.within_half_m/d.scheduled
    d['bad']=100*d.outside_half_m/d.scheduled
    d['off']=100*(1-d.coverage)
    fig,(u,v)=two(w=(1.02,1),h=4.0)
    head(u,'A.  The same 504 deadlines')
    h=g.query("match=='complete' and key=='walk'").sort_values('width')
    assert h.n.nunique()==1 and h.n.iloc[0]==504
    for field,c,lab,y in [('p95',IR,'P95',.14),('median',LH,'Median',-.21)]:
        data=h[field]
        u.plot(np.arange(4),data,color=c,marker='o',ms=6,label=lab)
        for j,f in enumerate(data):
            u.text(j+(.09 if field=='p95' and j==1 else 0),f+y,f'{f:.2f}',fontsize=11,color=c,va='center',ha='center')
    u.set(xticks=np.arange(4),xticklabels=['125','250','500','1000'],xlabel='Window (ms)',ylabel='Planar error at deadline (m)',
          ylim=(-.1,3.45),yticks=[0,.5,1,1.5,2,2.5,3],xlim=(-.22,3.27))
    u.legend(loc='upper right')
    head(v,'B.  All scheduled deadlines')
    labels=[];index=[]
    for t,x in enumerate(d.width.unique()):
        for k,l in [('single','Raw'),('median','Median'),('gate','Gate')]:
            index.append(d[(d.method==k)&(d.width==x)].iloc[0])
            labels.append(f'{x*1000:.0f} ms' if l=='Median' else '')
    p=pd.DataFrame(index)
    X=np.arange(len(p))+np.repeat(np.arange(4)*.75,3)
    base=np.zeros(len(p))
    for field,lab,c in [('good','≤ 0.5 m',IR),('bad','> 0.5 m',BAD),('off','No fix',RULE)]:
        v.barh(X,p[field],left=base,color=c,height=.86,label=lab)
        base+=p[field].values
    v.set(yticks=X,yticklabels=labels,ylim=(X.max()+.8,-2.25),xlim=(0,100),xlabel='Fraction of time (%)',xticks=[0,20,40,60,80,100])
    v.grid(False)
    v.legend(loc='upper center',ncol=3,fontsize=10.5,columnspacing=1.0,handlelength=1.1)
    for j,lab in enumerate(['Raw','Median','Gate']):
        v.text(1.7,X[j],lab,fontsize=9.5,va='center',color='#ffffff',bbox=dict(edgecolor='none',facecolor='#19598b',pad=.45))
    save(fig,'passive-deadlines')
    fig,(u,v)=two(w=(1.05,1),h=4.05)
    head(u,'A.  One calibration, four recordings')
    f=a.query("width==1 and model in ('bartlett','angular') and key in ('sw','circle','still','walk')").copy()
    p=f.pivot(index='key',columns='model',values='p95').loc[['circle','walk','sw','still']]
    for j,key in enumerate(['angular','bartlett']):
        u.bar(np.arange(4)+(2*j-1)*.17,p[key],width=.32,label=['Single angle','Full spectrum'][j],color=[IMU,IR][j])
    u.set(xticks=np.arange(4),xticklabels=['Circle','Walk','Meander','Still'],xlabel='Test recording',ylabel='End-point P95 (m)',ylim=(0,5.12))
    u.legend(loc='upper center',ncol=2,fontsize=10.7)
    head(v,'B.  A person standing in place')
    x=csv('passive/poses-nw').query("key=='still' and width==1 and model in ('angular','bartlett')")
    for name,c,label in [('angular',IMU,'Single angle'),('bartlett',IR,'Full spectrum')]:
        part=x[x.model==name]
        v.plot(part.end,part.error_end,c=c,label=label,lw=1.5)
    v.set(xlim=(0,83),xlabel='Time (s)',ylabel='Planar error (m)',ylim=(0,5.12))
    v.legend(loc='upper center',ncol=2,fontsize=10.7)
    save(fig,'passive-stationary')
if __name__=='__main__':main()
