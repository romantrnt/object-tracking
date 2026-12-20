"""Out-of-time replay on measured stationary records. No motion or optical data inferred."""
from static_source import *
from independent_score import source,seal,start,write
from common import norm,mv
from scipy.spatial.transform import Rotation
import pandas as pd
from pathlib import Path
GZ=np.array([0.,0.,9.80665])
STRIDE,BASE,TRAIN=20000,2000,800
def windows():
    # Consume all complete, consecutive stride blocks. The first 2000 measurements
    # set the local mean. Then integrate from that boundary for exactly two seconds.
    buf=np.empty((0,8))
    count=0
    before=get(DATA/'verified.json')
    assert before['md5']==MD5
    for lo,n,path in blocks():
        x=decode(path,n)
        assert hashlib.sha256(x).hexdigest()==before['blocks'][path.name]['raw_sha256']
        v=np.concatenate((buf,x))
        limit=len(v)//STRIDE*STRIDE
        u=v[:limit].reshape(-1,STRIDE,8)
        for a in u:
            yield a[:BASE].mean(0),a[BASE:BASE+406].copy()
            count+=1
        buf=v[limit:].copy()
    assert count==N//STRIDE and len(buf)==N%STRIDE
def coast(raw,reference,Q,clock=False):
    t=raw[:,:,0]-raw[:,:1,0]
    if clock:t=np.broadcast_to(np.arange(raw.shape[1])/200.,t.shape)
    assert (t[:,-1]>=2.).all() and np.all(np.diff(t,axis=1)>0)
    R=np.tile(np.eye(3),(len(raw),1,1));p=np.zeros((len(raw),3));v=p.copy()
    w=(raw[:,:,1:4]-reference[:,None,:3])@Q.T
    f=(raw[:,:,4:7]-reference[:,None,3:])@Q.T+GZ
    rows=[]
    high=np.zeros(len(raw));limit=np.zeros(len(raw))
    k=np.zeros(len(raw),dtype=int)
    for stop in (.25,.5,1.,2.):
        # Split a step at a reporting boundary, without consulting any future rate.
        while np.any(limit<stop):
            end=np.minimum(stop,t[np.arange(len(t)),k+1])
            dt=(end-limit)
            idx=np.arange(len(t))
            assert dt.min()>=0
            rot=Rotation.from_rotvec(w[idx,k]*dt[:,None]/2).as_matrix()
            mid=R@rot
            a=mv(mid,f[idx,k])-GZ
            p+=v*dt[:,None]+.5*a*dt[:,None]**2
            v+=a*dt[:,None]
            R=mid@rot
            high=np.maximum(high,norm(p)*1e3)
            k=k+(t[idx,k+1]<=end)
            limit=end
        turn=Rotation.from_matrix(R).magnitude()*180/np.pi
        rows.append(pd.DataFrame(dict(end_s=stop,drift_mm=1000*norm(p),peak_mm=high,
             x_mm=p[:,0]*1000,y_mm=p[:,1]*1000,z_mm=p[:,2]*1000,
             speed_mm_s=norm(v)*1000,angle_deg=turn)))
    return rows
def run(key,name):
    base=source(key)
    assert get(base/'setup.json')['source_sha256']==get(DATA/'verified.json')['sha256']
    m,raw=map(np.array,zip(*windows()))
    n=len(m)
    # A single reference direction defines axes for all windows. No evaluation data enter this rotation.
    Q=Rotation.align_vectors(GZ/norm(GZ),m[0,4:7]/norm(m[0,4:7]))[0].as_matrix()
    fixed=np.tile(m[0,1:7],(n,1))
    reg=np.column_stack((np.ones(n),m[:,7]-m[:TRAIN,7].mean()))
    coef=np.linalg.lstsq(reg[:TRAIN],m[:TRAIN,1:7],rcond=None)[0]
    # Direct mechanization checks on irregular time steps.
    check=raw[:4].copy();check[:,:,1:7]=0.
    zero=np.zeros((4,6))
    assert max(v.peak_mm.max() for v in coast(check,zero,np.eye(3)))==0
    check[:,:,4]=.25
    assert abs(coast(check,zero,np.eye(3))[-1].drift_mm.max()-500)<1.e-7
    check[:,:,4]=0.;check[:,:,3]=np.pi/4
    q=coast(check,zero,np.eye(3))[-1]
    assert abs(q.angle_deg.min()-90)<1e-9 and q.peak_mm.max()<1e-7
    records=[]
    for method,cal in [('frozen',fixed),('mean',np.broadcast_to(coef[0],fixed.shape)),
                       ('thermal',reg@coef),('local',m[:,1:7]),('nominal',m[:,1:7])]:
        for r in coast(raw[TRAIN:],cal[TRAIN:],Q,method=='nominal'):
            r['index']=np.arange(TRAIN,n)
            r['method']=method
            r['start_s']=raw[TRAIN:,0,0]
            r['temp_C']=m[TRAIN:,7]
            r['outside_train_temp']=(r.temp_C<m[:TRAIN,7].min())|(r.temp_C>m[:TRAIN,7].max())
            records.append(r)
        print(method,n-TRAIN,flush=True)
    rows=pd.concat(records,ignore_index=True)
    stats=[]
    for (method,s),tab in rows.groupby(['method','end_s']):
        item=dict(method=method,end_s=s,n=len(tab),failures=(tab.peak_mm>20).sum(),
                  beyond_temperature=tab.outside_train_temp.sum())
        for f in ('drift_mm','peak_mm','angle_deg'):
            for p in [50,95,99,100]:item[f+'_p'+str(p)]=np.percentile(tab[f],p,method='inverted_cdf')
        stats.append(item)
    out=start(name,'BA')
    summary=pd.DataFrame(stats)
    write(out,summary,'stats.csv');write(out,rows,'draws.csv.gz')
    print(summary[summary.end_s==2][['method','n','failures','beyond_temperature','peak_mm_p50','peak_mm_p95','peak_mm_p100','angle_deg_p95']].round(5).to_string(index=False))
    seal(out,dict(attribution=ATTRIBUTION,source=key,manifest=sha(base/'manifest.json'),stride=STRIDE,prior=BASE,train=TRAIN,test=n-TRAIN,
      basis=Q,thermal=coef,centre_temperature=m[:TRAIN,7].mean(),train_temp_range=[m[:TRAIN,7].min(),m[:TRAIN,7].max()],
      train_end_s=raw[TRAIN-1,0,0],first_test_s=raw[TRAIN,0,0],test_end_s=raw[-1,0,0]+2,
      assumptions='Stationary record, effective offset includes mounting and gravity. Fixed basis from first mean. Known exact initial orientation, position and zero velocity on every test. Subtract fitted six-vector then add standard upward gravity to specific force. Body rate constant over each interval. Midpoint attitude, exact horizon. Nominal is a clock sensitivity control with the local mean.',
      scope='Measured at rest, synthetic release of motion constraints. Zero-motion truth assumed from experiment. A thermal fit exploits the preceding temperature only. No moving target, hardware guarantee, independent motion reference or static detector tested.'),['static_coast.py','static_source.py'])
if __name__=='__main__':run(*sys.argv[1:3])
