"""Condition, calibrate, then check the ideal sweep fit against unavailable and biased cases."""
from plates import *
from common import NODES,TIP,norm,hit,dump,folder
from sweeps import OMEGA,SD,fit
def control():
    out=folder('sweeps')
    src=array('sweeps/input');ref=array('sweeps/truth');m=array('sweeps/fit')
    q={key:src[key] for key in src.files}
    np.testing.assert_array_equal(m['one_mask'],m['two_mask'])
    np.testing.assert_allclose(m['one_p'],m['two_p'],equal_nan=True)
    a=q['station'];s=q['source']
    bad=q['measured']+4.e-6*(a==2)
    # Known stationary control points. A sensor independent of the moving body.
    rng=np.random.default_rng(26135)
    points=rng.uniform([3.,4.,.55],[7.,7.,2.45],(64,3))
    surveyed=points+rng.normal(0,.0005,(64,3))
    pick=np.array([np.flatnonzero((a==2)&(q['plane']==i))[0] for i in [0,1]])
    def angle(p):
        return np.arctan2((p-NODES[2])@q['ray'][pick].T,(p-NODES[2])@q['axis'][pick].T)
    dt=angle(points)/OMEGA+4e-6+rng.normal(0,SD,(64,2))
    observed=dt-angle(surveyed)/OMEGA
    k=np.arange(64)%4!=0
    phase=observed[k].mean()
    np.savez_compressed(out/'phase.npz',control_m=surveyed,gold_m=points,training=k,delay_s=dt,
        observed_s=observed,axis=q['axis'][pick],ray=q['ray'][pick],station=NODES[2])
    p,r,rank,ok,rms,S=fit(q,m['offset_mask'],bad-phase*(a==2),True)
    tip=p+r@TIP;gold=ref['p']+ref['r']@TIP
    assert ok.all()
    e=norm(tip-gold)*1000
    f=norm(hit(tip,r[...,1])-hit(gold,ref['r'][...,1]))*1000
    df=pd.DataFrame(dict(case='corrected',t_s=q['centre'],events=m['offset_mask'].sum(-1),rank=rank,accepted=ok,
        min_singular_per_m=S[:,-1],rms_mrad=1000*rms,tip_mm=e,wall_mm=f))
    series=pd.concat([csv('sweeps/frames'),df],ignore_index=True)
    singular=series.min_singular_per_m.values
    series['weak_mm']=np.divide(1000*SD*OMEGA,singular,out=np.full_like(singular,np.inf),where=singular>0)
    series['keep']=series.accepted&(series.weak_mm<=10)
    series.to_csv(out/'gated.csv',index=False)
    stats=[]
    for name,x in series.groupby('case',sort=False):
        valid=x.accepted
        score=lambda y:np.percentile(y[np.isfinite(y)],95) if np.isfinite(y).any() else np.nan
        stats.append([name,valid.sum(),x.keep.sum(),(x.keep&(x.tip_mm<=20)).sum(),(x.keep&(x.wall_mm<=20)).sum(),
          score(x.weak_mm),score(x.tip_mm),score(x.wall_mm)])
    stats=pd.DataFrame(stats,columns='case converged kept kept_tip_20 kept_wall_20 weak95_mm tip95_mm wall95_mm'.split())
    print(stats.round(4).to_string(index=False))
    stats.to_csv(out/'decision.csv',index=False)
    result=dict(seed=26135,control_sd_mm=.5,known_offset_us=4,estimate_us=phase*1e6,fitted_points=int(k.sum()),
       heldout_points=int((~k).sum()),heldout_rms_us=np.sqrt(np.mean((observed[~k]-phase)**2))*1e6,
       diagnostic='Worst local scaled coordinate deviation from timestamp noise alone. 180 mm scales right attitude increments. Post hoc cutoff at 10 mm.',
       one_equals_two=True)
    dump(out/'calibration.json',result);print(result)
    render(q,m,series,stats)
def render(q,m,series,stats):
    fig,(a,b)=two(w=(1.07,1),h=4.45)
    j=78
    head(a,'A.  Sweep times on the moving rail')
    for i in range(4):
        for l in range(2):
            y=i*2+l
            x=(q['measured'][j]-q['centre'][j])*1e3
            mask=(q['station']==i)&(q['plane']==l)&m['open_mask'][j]
            keep=mask&m['screen_mask'][j]
            lost=mask&~m['screen_mask'][j]
            a.vlines((q['nominal'][j,y*12]-q['centre'][j])*1e3,y-.26,y+.26,color=MUTED,lw=1.2)
            a.scatter(x[keep],q['receptor'][keep]/25+y-.22,marker='o',facecolor=LH,edgecolor=LH,s=22,lw=.5,zorder=3)
            a.scatter(x[lost],q['receptor'][lost]/25+y-.22,marker='x',color=BAD,lw=1.3,s=22,zorder=3)
    a.set(xlim=(-9,9),ylim=(7.7,-.7),yticks=range(8),xticks=range(-8,9,2),yticklabels=['N%d   %s'%(i+1,l) for i in range(4) for l in ['H','V']],xlabel='Time relative to frame centre (ms)')
    a.scatter([],[],color=LH,s=22,label='Clear');a.scatter([],[],marker='x',color=BAD,s=22,label='Blocked')
    a.legend(loc='upper right',bbox_to_anchor=(1.,1.01),fontsize=11,facecolor='#ffffff',frameon=True,framealpha=1.,edgecolor='none')
    head(b,'B.  Geometry and timing faults')
    sub=stats.set_index('case').loc[['open','grouped','screen','offset','corrected','one','rear']]
    y=np.arange(len(sub))
    for i,(key,c,label) in enumerate([('weak95_mm',MUTED,'Weakest axis'),('tip95_mm',IR,'Tip'),('wall95_mm',LH,'Wall')]):
        b.scatter(sub[key],y+(i-1)*.19,s=30,marker=['D','o','^'][i],label=label,color=c,zorder=4)
    b.axvline(20,color=BAD,ls=':',lw=1.05)
    b.set(xscale='log',xlim=(.8,4000),ylim=(7.35,-.63),yticks=y,yticklabels=['Timed','Grouped','Screen','+4 µs','Calibrated','N3 only','Rear ring'],xlabel='95th percentile (mm)')
    b.legend(loc='lower center',fontsize=10.3,ncol=3,columnspacing=.8,handlelength=1)
    save(fig,'sweeps')
if __name__=='__main__':control()
