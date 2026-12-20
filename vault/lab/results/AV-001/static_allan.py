"""Streaming overlapping Allan deviation and reference checks for TUM VI static2.
Acceleration and angular velocity are rates for the purpose of this statistic.
"""
from static_source import *
from independent_score import seal,start,write
from allan_wheel import load,DIGEST
import pandas as pd
from collections import Counter
FREQ=200.
M=np.unique(np.r_[1,2,3,4,8,16,32,64,100,128,200,600,200000,1200000,
                   np.rint(np.geomspace(4,200,12)),np.rint(np.geomspace(200,200000,12)),np.rint(np.geomspace(200000,1200000,12))]).astype(int)
AXES=['gx','gy','gz','ax','ay','az']
class Accumulator:
    def __init__(self,m=M,cols=6):
        self.m=np.array(m,dtype=int);self.n=0
        self.total=np.zeros((len(m),cols));self.count=np.zeros(len(m),dtype=np.int64)
        self.tail=np.zeros((0,cols))
    def append(self,x):
        old=len(self.tail)
        rows=np.vstack([self.tail,x])
        # Remove one mean per working buffer to reduce cancellation. Differences are invariant.
        u=np.ascontiguousarray(rows.T)
        u-=u.mean(axis=1)[:,None]
        c=np.zeros((u.shape[0],u.shape[1]+1));np.cumsum(u,axis=1,out=c[:,1:])
        for i,k in enumerate(self.m):
            first=max(0,old-2*k+1);n=len(rows)+1-2*k-first
            if n<=0:continue
            # Each difference is counted on the block containing its last sample.
            diff=c[:,first+2*k:]-2*c[:,first+k:-k]
            diff+=c[:,first:-2*k]
            assert diff.shape[1]==n
            self.total[i]+=np.einsum('ij,ij->i',diff,diff)/(2*k*k)
            self.count[i]+=n
        self.tail=rows[-(2*self.m.max()-1):].copy();self.n+=len(x)
        assert np.array_equal(self.count,np.maximum(0,self.n+1-2*self.m))
    def deviation(self):
        assert (self.count>0).all()
        return np.sqrt(self.total/self.count[:,None])
def direct(x,k):
    y=np.lib.stride_tricks.sliding_window_view(x,k,axis=0).mean(axis=-1)
    return np.sqrt(np.mean((y[k:]-y[:-k])**2,axis=0)/2)
def tests():
    rng=np.random.default_rng(946732)
    m=np.array([1,2,4,7,9,16,53,100,197])
    z=rng.normal(size=(2001,6))
    t=Accumulator(m)
    for x in np.array_split(z,21):t.append(x)
    assert np.allclose(t.deviation(),np.array([direct(z,k) for k in m]),rtol=1e-11,atol=1e-12)
    a=Accumulator(m);a.append(z+177.);assert np.allclose(t.deviation(),a.deviation(),atol=1.e-12)
    a=Accumulator(m);a.append(np.ones_like(z));assert np.max(a.deviation())==0
    a=Accumulator(m);a.append(np.arange(len(z))[:,None]*np.ones(6))
    assert np.allclose(a.deviation(),m[:,None]/np.sqrt(2))
    a=Accumulator([1,4,50]);a.append(rng.standard_normal((250000,6)))
    assert np.max(np.abs(a.deviation()*np.sqrt(a.m[:,None])-1))<.055
    print('Direct windows, arbitrary boundaries, constant, ramp and white rate tests passed.')
def reference(x):
    at=load()
    m=M[M*2<len(x)-1]
    t=Accumulator(m)
    for y in np.array_split(x,7):t.append(y)
    a=t.deviation()
    out=[]
    for j,col in enumerate(AXES):
        tau,b,_,n=at.oadev(x[:,j],rate=FREQ,data_type='freq',taus=m/FREQ)
        assert np.allclose(tau,m/FREQ) and np.array_equal(t.count,n)
        for idx,k in enumerate(m):
            out.append(dict(axis=col,n=t.n,m=k,pairs=t.count[idx],stream=a[idx,j],library=b[idx],relative=abs(a[idx,j]/b[idx]-1.)))
    rel=max(r['relative'] for r in out)
    assert rel<1e-7
    print('AllanTools',at.__version__,'agreements',len(out),'max relative',rel)
    return out
def fits(adev,dt):
    trials=[]
    for instrument,axis in [('accel',[3,4,5]),('gyro',[0,1,2])]:
        for white,published in ((True,1.4e-3 if instrument=='accel' else 8e-5),(False,8.6e-5 if instrument=='accel' else 2.2e-6)):
            band=(M>=4)&(M<=200) if white else (M>=200000)&(M<=1200000)
            slope=-.5 if white else .5
            regular=[1,2] if instrument=='gyro' and not white else axis
            for group,axes in [('paper',regular),('xyz',axis),*[(AXES[i],[i]) for i in axis]]:
                y=adev[band][:,axes].mean(axis=1)
                for period,name in [(.005,'nominal'),(dt,'observed')]:
                    tau=M[band]*period
                    offset=(np.log(y)-slope*np.log(tau)).mean()
                    estimate=np.exp(offset)*(1 if white else np.sqrt(3.))
                    unconstrained=np.polyfit(np.log(tau),np.log(y),1)[0]
                    trials.append(dict(sensor=instrument,term='white' if white else 'bias',axes=group,
                                clock=name,dt=period,n_tau=len(tau),first=tau[0],last=tau[-1],slope_fixed=slope,
                                slope_free=unconstrained,estimate=estimate,reported=published,ratio=estimate/published,
                                kalibr=published*(2 if white else 10)))
    return pd.DataFrame(trials)
def run(key):
    tests()
    config=get(DATA/'verified.json')
    assert config['md5']==MD5 and config['shape']==[N,8]
    t=Accumulator()
    head=(DATA/'header').read_bytes();h=hashlib.sha256(head);md=hashlib.md5(head)
    histogram=Counter();rows=[];prev=None
    smooth=[];snap=[]
    started=time.monotonic()
    for lo,n,p in blocks():
        x=decode(p,n)
        assert hashlib.sha256(x).hexdigest()==config['blocks'][p.name]['raw_sha256']
        h.update(x);md.update(x)
        if not lo:
            origin=x[0,0]
            ref=reference(x[:262144,1:7])
        dt=np.diff(np.r_[prev,x[:,0]]) if prev is not None else np.diff(x[:,0])
        prev=x[-1,0]
        assert dt.min()>0
        dct=np.unique(np.rint(dt*1e6).astype('int64'),return_counts=True)
        histogram.update(dict(zip(*dct)))
        g=dict(begin=lo,n=n,t0=x[0,0],t1=prev,min_ms=dt.min()*1e3,max_ms=dt.max()*1e3,
               above_7p5ms=(dt>.0075).sum(),temp0=x[0,7],temp1=x[-1,7])
        for j,col in enumerate(AXES+['temperature']):
            g[col+'_mean']=x[:,j+1].mean();g[col+'_sd']=x[:,j+1].std()
        rows.append(g)
        t.append(x[:,1:7])
        # Distinct descriptive intervals for the thermal check. Retain partial last intervals.
        for i in range(0,n,20000):
            v=x[i:i+20000]
            smooth.append(dict(t0=v[0,0],t1=v[-1,0],n=len(v),**dict(zip(AXES+['temperature'],v[:,1:].mean(axis=0)))))
        if lo//CHUNK%8==0:print(t.n,round(time.monotonic()-started,1),flush=True)
    assert h.hexdigest()==config['sha256'] and md.hexdigest()==MD5
    assert t.n==N and sum(histogram.values())==N-1
    dt=(prev-origin)/(N-1)
    dv=t.deviation()
    fit=fits(dv,dt)
    out=start(key,'AV')
    write(out,pd.DataFrame(dict(m=M,tau_s=M/FREQ,actual_s=M*dt,pairs=t.count,**dict(zip(AXES,dv.T)))),'oadev.csv')
    write(out,pd.DataFrame(sorted(histogram.items()),columns=['microseconds','count']),'cadence.csv')
    for nm,tab in [('blocks',rows),('segments',smooth),('reference',ref),('fit',fit)]:write(out,tab,nm+'.csv')
    print(fit.query("axes=='paper' and clock=='nominal'").to_string(index=False))
    print(N,prev-origin,dt,sum(r['above_7p5ms'] for r in rows))
    seal(out,dict(attribution=ATTRIBUTION,url=URL,source_md5=MD5,source_sha256=h.hexdigest(),allantools=DIGEST,
         sample_count=N,average_interval_s=dt,t0=origin,t1=prev,
         method='All contiguous, fully overlapping rate differences, no resampling. Average axis deviations before unweighted least squares in log units. Nominal windows also used for the mean-cadence fit.',
         assumptions='Columns t s, gyro rad/s, acceleration m/s^2, temperature deg C. Stationary record in instrument coordinates. No gravity or thermal regression is removed. Means cancel pairwise.'),
         ['static_allan.py','static_source.py','allan_wheel.py','static.md'])
if __name__=='__main__':
    if sys.argv[1]=='--check':
        tests()
        reference(decode(next(blocks())[2],CHUNK)[:262144,1:7])
    else:run(sys.argv[1])
