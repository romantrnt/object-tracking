"""Causal multi-target dispatcher and one bounded state history per active visit."""
from __future__ import annotations
import math
from dataclasses import dataclass
from collections import Counter,defaultdict
import numpy as np
from common import NODES,TIP,norm,tr
from room import IDS,A,B,identify,CONTRASTS
import sqrt_filter as sf
W=12
@dataclass(frozen=True)
class Routed:
    sensor:str
    capture:int
    stamp:int
    visit:int
    device:str
    obs:int
    value:object
    anchor:int
def local_clock(d,episode):
    # Affine clock fit before operation. Two labelled synchronization pulses, independent of trajectory.
    offset=(170000 if d==A else 330000)+episode*53001
    slope=1.+(42 if d==A else -55)*1e-6
    return offset,slope
def route(items,cfg,active):
    """Never see source truth or the sorted order in the coded policy.
    Every independently decoded symbol in a camera exposure must be unique.
    """
    rows=[];drops=[]
    img=[e for e in items if e.sensor=='camera']
    codes=Counter(identify(e.pattern) for e in img)
    # A deliberate unlabelled control: sort image X in one noisy exposure and bind by sorted active destinations.
    naive={}
    if cfg.optics=='order':
        active_keys=sorted(active)
        for i,e in enumerate(sorted(img,key=lambda a:a.value[0][0,0])):
            naive[e.key]=active_keys[i]
    for e in items:
        d=e.endpoint
        if e.sensor=='camera':
            if cfg.optics=='order':d=naive[e.key]
            else:
                d=identify(e.pattern)
                if d is None or codes[d]!=1:
                    drops.append((e.key,'ambiguous'));continue
        if d not in active:
            drops.append((e.key,'unregistered'));continue
        ep=active[d]
        # A camera is already on the master clock. Radio and sweep sensors have per-visit clocks.
        if e.sensor=='camera':stamp=e.tick*10000;t=e.tick;delay=1+(IDS.index(d) if cfg.budget=='common' and not cfg.fast_optics else 0)
        else:
            b,a=local_clock(d,ep);stamp=round(b+e.tick*10000*a)
            slope=(round(b+a*1_000_000)-b)/1_000_000
            t=round((stamp-b)/slope/10000)
            delay=(1 if cfg.fast_optics else 2) if e.sensor=='sweep' else [7,4,9,3,5,8,5][(t+2*e.anchor)%7]
        if e.sensor=='camera' and e.camera_delay_ticks is not None:
            if type(e.camera_delay_ticks) is not int or e.camera_delay_ticks<1:
                raise ValueError('camera delivery must follow exposure')
            delay=e.camera_delay_ticks
        rows.append((e.tick+delay,Routed(e.sensor,t,stamp,ep,d,e.key,e.value,e.anchor)))
    return rows,drops
class Track:
    """State is absent until an absolute coded pose is received. Cold start uses no reference velocity."""
    def __init__(self,device,episode,start,gate=True):
        self.device=device;self.visit=episode;self.start=start;self.gate=gate
        self.imu={};self.obs={};self.states={};self.origin=None;self.last=None;self.current=None
        self.k=start-1;self.total=Counter();self.first_optical=None;self.last_tip=None
    def ingest(self,k,imu,inbox):
        assert k==self.k+1;self.k=k
        self.imu[k]=imu;self.obs[k]={}
        first=k;decisions=[];changed=0
        for e in sorted(inbox,key=lambda a:(a.capture,a.sensor,a.anchor,a.obs)):
            t=e.capture;key=(e.sensor,e.anchor)
            if e.device!=self.device:reason='route'
            elif e.visit!=self.visit:reason='visit'
            elif t<self.start:reason='before'
            elif t>k:reason='future'
            elif t<k-W:reason='expired'
            elif self.origin is not None and t<=self.origin:reason='preinit'
            elif key in self.obs[t]:reason='duplicate'
            elif self.origin is None and e.sensor=='range':reason='no_pose'
            else:
                if e.sensor!='range':
                    if self.origin is None:
                        self.origin=t;self.first_optical=k
                        p,r=e.value
                        x=sf.initialize(p.copy(),np.zeros_like(p),r.copy())
                        sd,deg=CONTRASTS[e.sensor]
                        std=np.repeat([sd,2.5,np.deg2rad(deg),.055,.004],3)
                        self.states[t]=x._replace(root=np.broadcast_to(np.diag(std),(len(p),15,15)))
                        self.last=t
                    self.last=max(self.last,t)
                if t>self.origin:self.obs[t][key]=e
                first=min(first,max(self.origin+1,t))
                reason='use'
            self.total[reason]+=1
            decisions.append((e,reason))
        if self.origin is not None:
            first=max(self.origin+1,first)
            x=self.states[first-1]
            for t in range(first,k+1):
                u=self.imu[t]
                x=sf.predict(x,u[:,:3],u[:,3:])
                for tag,e in sorted(self.obs[t].items()):
                    if e.sensor=='range':
                        x,nis,reject=sf.ranging(x,e.value,NODES[e.anchor],gate=self.gate)
                    else:x=sf.optical(x,*e.value,*CONTRASTS[e.sensor])
                self.states[t]=x
                changed+=1
            self.current=x
        # W is inclusive. A delayed measurement at k-W needs the preceding posterior.
        self.imu.pop(k-W-1,None);self.obs.pop(k-W-1,None);self.states.pop(k-W-2,None)
        assert len(self.imu)<=W+1 and len(self.states)<=W+2
        return decisions,changed
    def usable(self):
        if self.current is None or self.last-self.origin<8:return 'acquiring'
        if self.k-self.last>8:return 'expired'
        return None
class Dispatcher:
    def __init__(self,cfg):
        self.cfg=cfg
        self.active={};self.generation={d:0 for d in IDS}
        self.first={d:0 for d in IDS}
        self.history=defaultdict(list);self.cost=Counter()
    def synchronize(self,k,live):
        for d in IDS:
            if d not in live:self.active.pop(d,None)
            elif self.generation[d]!=live[d]:
                assert live[d]>self.generation[d]
                self.generation[d]=live[d];self.first[d]=k
                self.active[d]=Track(d,live[d],k,self.cfg.rf!='bias_open')
    def receive(self,k,imu,exposures):
        addressed={d:x.visit for d,x in self.active.items()}
        dispatched,dropped=route(exposures,self.cfg,addressed)
        for t,obs in dispatched:self.history[t].append(obs)
        now=defaultdict(list)
        verdict=[]
        # Preserve the capture binding even when an instrument has left and another has appeared.
        for x in self.history.pop(k,[]):
            if x.device not in self.active:verdict.append((x,'absent'))
            elif (self.cfg.on_demand and x.sensor=='range' and self.active[x.device].visit==x.visit
                  and self.active[x.device].last is not None and k-self.active[x.device].last<=4):
                # Before processing this tick: a recent accepted optical capture already constrains position.
                verdict.append((x,'recent_optics'))
            else:now[x.device].append(x)
        for d,x in self.active.items():
            v,m=x.ingest(k,imu[d],now[d])
            verdict+=v;self.cost[d,'transitions']+=m
        return dispatched,dropped,verdict
