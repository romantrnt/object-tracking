"""Shared, synthetic 10 m room. Generate blind observations separately from the two-device receiver."""
from dataclasses import dataclass
from collections import defaultdict,Counter
from pathlib import Path
import csv,itertools,math
import numpy as np
from scipy.spatial.transform import Rotation
from common import NODES,TIP,TAG,G,norm,hit,mv,tr
from wire import IDS
A,B=IDS
DT=.01;T=800
ROOT_NOISE={A:308221,B:935371}
# Two complementary symbols. A carrier still needs to be physically bound to the correct instrument.
SYMBOL={A:'00101101',B:'11010010'}
CONTRASTS={'camera':(.004,.18),'sweep':(.007,.30)}
DARK=((168,368),(696,753))
VISITS={
 'both':{A:[(0,T)],B:[(0,T)]},
 'first':{A:[(0,T)],B:[(102,387),(389,621),(682,T)]},
 'second':{B:[(0,T)],A:[(102,387),(389,621),(682,T)]},
 'alternate':{A:[(113,361),(420,620),(755,T)],B:[(0,235),(303,564),(755,T)]},
 'joint':{A:[(0,102),(105,357),(462,733)],B:[(0,102),(105,357),(462,733)]}}
def truth(device,shift=0):
    """Piecewise constant specific force on the previous orientation. The two projections cross, the bodies do not."""
    sign=1 if device==A else -1
    t=np.arange(T+4)*DT
    phase=np.pi*(t-2.6-DT*shift)/2.4
    v=np.column_stack((sign*1.25*np.pi/2.4*np.cos(phase),.19*np.cos(1.4*t),
                       sign*.10*np.pi/2.4*np.cos(phase)+.05*np.cos(2.3*t)))
    p=np.zeros_like(v)
    p[0]=[5+sign*1.25*np.sin(phase[0]),5-sign*.25,1.5+sign*.1*np.sin(phase[0])]
    p[1:]=p[0]+np.cumsum(DT*(v[1:]+v[:-1])/2,axis=0)
    r=Rotation.from_euler('ZXY',np.column_stack((sign*.29*np.sin(phase),sign*.093*np.sin(1.6*t),
                 .28*np.sin(2.8*t+.6*sign)))).as_matrix()
    f=mv(tr(r[:-1]),np.diff(v,axis=0)/DT-G)
    w=Rotation.from_matrix(tr(r[:-1])@r[1:]).as_rotvec()/DT
    tip=p+r@TIP;axis=r[...,1]
    wall=hit(tip,axis)
    assert np.isfinite(wall).all()
    return dict(p=p,v=v,r=r,force=f,omega=w,tip=tip,axis=axis,wall=wall)
def samples(device,n=32,shift=0):
    g=truth(device,shift)
    t=np.arange(T)
    # The same physical IMU keeps its bias evolution while the host is blind or a device is away.
    rng=np.random.SeedSequence(ROOT_NOISE[device]).spawn(n)
    z=np.stack([np.random.default_rng(seed).standard_normal((T,39)) for seed in rng],axis=1)
    ba=.055*z[0,:,33:36]+.004*np.sqrt(DT)*np.cumsum(z[:,:,6:9],axis=0)
    bg=.004*z[0,:,36:39]+.0005*np.sqrt(DT)*np.cumsum(z[:,:,9:12],axis=0)
    imu=np.zeros((T,n,6))
    imu[1:,:,:3]=g['force'][:T-1,None]+ba[:-1]+.06*z[1:,:,:3]
    imu[1:,:,3:]=g['omega'][:T-1,None]+bg[:-1]+.006*z[1:,:,3:6]
    data={'imu':imu}
    for k,j in [('camera',12),('sweep',18)]:
        sd,deg=CONTRASTS[k]
        data[k+'_p']=g['p'][:T,None]+sd*z[:,:,j:j+3]
        rot=Rotation.from_rotvec(np.deg2rad(deg)*z[:,:,j+3:j+6].reshape(-1,3)).as_matrix()
        data[k+'_r']=g['r'][:T,None]@rot.reshape(T,n,3,3)
    q=g['p'][:T]+g['r'][:T]@TAG
    data['range_m']=norm(q[:,None,:]-NODES)[:,None]+.06*z[:,:,24:33]
    g.update(ba=ba,bg=bg)
    return data,g
def projection(g):
    """A separate external camera on the centre line, looking along +Y. Focal length 900 px."""
    return 900*(g['p'][:T,[0,2]]-[5.,1.5])/g['p'][:T,1:2]
def merged(a,b):
    # Conservative rejection when the two 60 mm diameter identification patches overlap in projection.
    return norm(projection(a)-projection(b))<=900*.03*(1/a['p'][:T,1]+1/b['p'][:T,1])
def visit(profile,device,k):
    return next((j for j,(a,b) in enumerate(VISITS[profile][device],1) if a<=k<b),0)
def blocked(k,device,mask):
    if mask=='clear':return False
    return any(i<=k<j for i,j in DARK) or (450<=k<560 and device==(B if mask=='reverse' else A))
def symbol(which,mode,k):
    code=SYMBOL[which]
    if mode=='swap' and 208<=k<341:return SYMBOL[B if which==A else A]
    if mode=='erased' and 208<=k<341:return '????????'
    if mode=='degraded' and 208<=k<341:
        if k%8==0:return code[:1]+'??????'+code[-1:]
        return code[:2]+str(1-int(code[2]))+code[3:]
    return code
def identify(word):
    if len(word)!=8 or not set(word)<=set('01?') or word.count('?')>3:return None
    choices=[dev for dev,c in SYMBOL.items() if sum(x!='?' and x!=y for x,y in zip(word,c))<=1]
    return choices[0] if len(choices)==1 else None
@dataclass(frozen=True)
class Experiment:
    key:str
    profile:str='both'
    mask:str='mixed'
    budget:str='reserved'
    optics:str='coded'
    rf:str='clean'
    blind_sweep:bool=False
    codes:str='ok'
    physical_overlap:bool=False
    reverse:bool=False
    segment:int=0
    fast_optics:bool=False
    on_demand:bool=False
def radio_slots(path,label,segment):
    # Timestamps from the same two sources, rebased to one epoch, unused third-platform capacity left unused.
    # Only the scalar observation schedule is transferred. Map six station identifiers to room positions.
    out=defaultdict(list);layout=[0,1,2,3,4,6]
    with Path(path).open() as f:
        for r in csv.DictReader(f):
            if r['case']!=label or int(r['robot'])==3:continue
            elapsed=float(r['time_s'])-(3.+8*segment)
            k=math.floor(elapsed/DT+.5)
            if 0<=k<T:
                device=IDS[int(r['robot'])-1]
                out[k,device].append(layout[int(r['anchor'])])
    return out
@dataclass(frozen=True)
class Exposure:
    sensor:str
    tick:int
    key:int
    endpoint:str|None
    value:object
    anchor:int=-1
    pattern:str=''
    camera_delay_ticks:int|None=None
def batch(k,live,cfg,data,overlap,measured,seq):
    """Schedule the two sources together. Ground truth appears only in simulated image visibility.
    Source labels in the second item of the returned pair are held by the evaluator alone.
    """
    result=[];cost=Counter()
    def deliver(device,sensor,anchor=-1,pattern=''):
        n=seq[0];seq[0]+=1
        if sensor=='range':
            reading=data[device]['range_m'][k,:,anchor].copy()
            if cfg.rf in ('bias','bias_open') and device==A and 168<=k<368 and anchor in (0,4):reading+=.45
        else:reading=(data[device][sensor+'_p'][k],data[device][sensor+'_r'][k])
        endpoint=None if sensor=='camera' else device
        result.append((Exposure(sensor,k,n,endpoint,reading,anchor,pattern),device))
        cost[device,sensor]+=1
    def eligible(device,index):
        if cfg.budget=='enough':return True
        if cfg.budget=='priority':return device==live[0]
        return device==IDS[index%2] or (len(live)==1 and cfg.budget=='elastic')
    for device in live:
        # Phase plan: a two-job budget per 40 ms. Here camera jobs may start 10 ms apart.
        if cfg.budget=='common':camera_due=k%4==2
        elif cfg.budget=='phase':camera_due=k%4==2+IDS.index(device)
        else:camera_due=not k%2 and eligible(device,k//2)
        if camera_due:
            cost[device,'camera_slot']+=1
            if not blocked(k,device,cfg.mask) and not (len(live)==2 and cfg.physical_overlap and overlap[k]):
                deliver(device,'camera',pattern=symbol(device,cfg.codes,k))
        # Room sweeps are a broadcast. Each receiver reports its own pose here as an idealized service.
        if not k%4 and not cfg.blind_sweep and not blocked(k,device,cfg.mask):
            deliver(device,'sweep')
        if measured is not None:
            for m in measured[k,device]:deliver(device,'range',m)
        elif eligible(device,k) and cfg.rf!='off':
            a=(k//2 if cfg.budget in ('reserved','elastic','phase','common') else k)
            if cfg.budget=='elastic' and device!=IDS[k%2]:a+=4
            deliver(device,'range',a%len(NODES))
    cap=2 if cfg.budget in ('enough','common') else 1
    assert sum(v for (d,k0),v in cost.items() if k0=='camera_slot')<=cap
    if measured is None:assert sum(v for (d,k0),v in cost.items() if k0=='range')<=(2 if cfg.budget=='enough' else 1)
    if cfg.reverse:result.reverse()
    return result,cost
