"""Device-free motion from public, labelled recordings only. No live network or raw identifiers.
Strohmayer & Kampel, Wallhack1.8k v1.0.1, 10.5281/zenodo.13950918 (CC BY 4.0).
"""
from common import *
import io,zipfile,pandas as pd

LIB=ROOT/'library'/'datasets'/'CSI'
WALL=LIB/'wallhack1.8k.zip'
WHASH='68ab4888ae9b5eb2752e88a43aa1394349800a66e33c8aa1a469737bb2d5f9ca'
ESP=LIB/'ESP-Fi_dataset.rar'
EHASH='85f3df633c5b1a48ca4b1423467fce22821b21eeb3eed085a8d9f983dc156660'
SUB=np.r_[6:32,33:59]
LENGTHS=(.25,1.,4.)
NAMES={0:'empty',1:'walk',2:'walk_wave'}
GROUPS=['LB','LP','NB','NP']

def elapsed(ticks):
    ticks=np.asarray(ticks,dtype=np.int64)
    d=np.diff(ticks)
    d=np.where(d<-(2**31),d+2**32,d)
    if not ((d>0)&(d<10**6)).all():raise ValueError('unexplained receiver discontinuity')
    return np.r_[0,d.cumsum()]*1.e-6

def decode(z,f):
    parts=f.split('/')
    scene,antenna=parts[1:3]
    group=scene[0]+antenna[0];fn=Path(f).stem
    label=int(fn.startswith('w'))+int(fn.startswith('ww'))
    zone=int(fn[-1]) if label else 0
    assert group in GROUPS and fn in ['b1']+['w'*i+str(j) for i in range(1,3) for j in range(1,6)]
    keep=['rssi','local_timestamp','len','rx_state','first_word','data','class','x','y','z']
    x=pd.read_csv(z.open(f),usecols=keep)
    assert x['class'].eq(label).all() and x[['x','y','z']].eq(0).all().all()
    # Only the 52 legacy subcarriers in the dataset specification. Ignore the first four bytes.
    t=elapsed(x.local_timestamp)
    assert t[0]==0 and (np.diff(t)>0).all(),f
    valid=(x.rx_state.eq(0)&x['len'].eq(256)).to_numpy()
    declared=np.array([s.startswith('[') and s.endswith(']') and s.count(',')==255 for s in x.data])
    valid = valid & declared
    packets=x.data[valid]
    h=np.fromstring(','.join(u[1:-1] for u in packets),sep=',',dtype=np.int16)
    assert h.size==len(packets)*256
    iq=h.reshape(len(packets),128,2)[:,SUB,:].astype(float)
    mag=norm(iq)
    nonzero=(mag**2).sum(axis=1)>0
    t0=t[valid][nonzero]
    y=mag[nonzero]
    r=x.rssi.to_numpy()[valid][nonzero].astype(float)
    meta=dict(group=group,scene=scene,antenna=antenna,source=fn,zone=zone,action=NAMES[label],category=label,
              frames=len(x),bad_payload=int((~declared).sum()),rollovers=int(sum(np.diff(x.local_timestamp)<0)),usable=len(t0),duration_s=t[-1],median_dt_ms=np.median(np.diff(t0))*1000,
              gaps25ms=int(sum(np.diff(t0)>.025)),gap_max_s=np.diff(t0).max(),first_word=int(sum(x.first_word!=0)))
    return t0,y,r,meta

def cuts(t,width,period=.01):
    # Windows represent all complete elapsed intervals, including bad ones, relative to the first packet.
    n=int(np.floor((t[-1]+period)/width))
    idx=np.searchsorted(t,np.arange(n+1)*width,side='left')
    return idx[:-1],idx[1:]
def packet_features(mag,r):
    """All features use only this window. Remove common packet gain before comparing subcarriers."""
    rms=np.sqrt(np.mean(mag*mag,axis=1))
    u=mag/np.maximum(rms[:,None],1.e-8)
    delta=np.diff(u,axis=0)
    spread=np.sqrt(u.var(axis=0).mean())
    ds=np.sqrt(np.mean(delta*delta,axis=1))
    lag5=np.sqrt(np.mean((u[5:]-u[:-5])**2,axis=1))
    return [np.std(r),np.std(rms)/np.mean(rms),np.median(mag.std(axis=0)),spread,
            np.median(ds),np.median(lag5),np.median(lag5)/max(1.e-8,np.median(ds)),np.quantile(ds,.9),
            np.quantile(np.abs(r-np.median(r)),.9),np.median(u.std(axis=0)),np.quantile(u.std(axis=0),.85),
            np.median(np.abs(u-np.median(u,axis=0)))]
FEATURES='rssi_std gain_cv raw_sd spread diff1 diff5 ratio step90 rssi90 mid_sd high_sd mad'.split()
def windows(t,mag,r,meta,w):
    out=[];lo,hi=cuts(t,w)
    for k,(a,b) in enumerate(zip(lo,hi)):
        n=b-a
        dt=np.diff(np.r_[k*w,t[a:b],(k+1)*w]).max()
        ok=n>=int(np.ceil(.8*w*100)) and dt<=min(.125,w/2)+1e-9
        row=dict(group=meta['group'],source=meta['source'],category=meta['category'],zone=meta['zone'],width_s=w,
                 block=k,time_s=(k+1)*w,first=a,past=b,count=n,worst_gap_ms=1000*dt,available=ok)
        if ok:row.update(zip(FEATURES,packet_features(mag[a:b],r[a:b])))
        out.append(row)
    return out
def inventory(z):
    rows=[]
    for f in sorted(z.namelist()):
        if not f.endswith('Labels.csv'):continue
        c=f.split('/');g=c[1][0]+c[2][0]
        for k,kind,zone in pd.read_csv(z.open(f),header=None).values:
            rows.append(dict(group=g,split=c[-1].split('Labels')[0],frame=k,category=kind,zone=zone))
    return pd.DataFrame(rows)

def ingest():
    out=folder('wifi')
    assert sha(WALL)==WHASH
    logs=[];samples=[]
    with zipfile.ZipFile(WALL) as z:
        original=inventory(z)
        for file in sorted(z.namelist()):
            if not file.endswith('.csv') or 'spectrograms/' in file:continue
            t,mag,r,m=decode(z,file)
            logs.append(m)
            print(m['group'],m['source'],len(t),round(t[-1],3),flush=True)
            for w in LENGTHS:samples+=windows(t,mag,r,m,w)
    d=pd.DataFrame(logs);w=pd.DataFrame(samples)
    assert len(d)==44 and not w.duplicated(['group','source','width_s','block']).any()
    for title,table in [('records',d),('original-labels',original),('features',w)]:
        table.to_csv(out/(title+'.csv'),float_format='%.12g',index=False)
    print('Supplied labels',len(original),'duplicates within group',original.duplicated(['group','frame']).sum())
    print(original.groupby('group').size())
    print(d[['frames','usable','duration_s']].sum())
    print(w.groupby(['width_s','group']).available.agg(['size','sum']))
    dump(out/'acquisition.json',dict(sha256=WHASH,record='10.5281/zenodo.13950918',version='1.0.1',
        citation='J. Strohmayer and M. Kampel, Wallhack1.8k (2024), CC BY 4.0. Re-windowed and normalized.',
        fields=FEATURES,subcarriers=SUB,widths_s=LENGTHS,availability='>=80% of nominal packets and no gap >125ms including window edges.',
        notes='One empty file per condition. No static person, pose, hardware synchronization to a tool or optical visibility labels.'))
if __name__=='__main__':ingest()
