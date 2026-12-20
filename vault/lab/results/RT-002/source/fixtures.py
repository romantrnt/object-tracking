"""Causal input generator and scoring fixtures for a bounded history trial."""
from collections import defaultdict
from dataclasses import replace
import numpy as np
from navigation import standard,packets,replay
from synthetic import create
from receiver import Packet,Receiver,render
SCHEDULE=(5,8,5,12,6,18,5,5,9,7,12,5,28,6,5,11,24,5,9,28)
WINDOWS=(2,5,8,12,20,28)
MODES=('off','ranges','biased','gate')
T=420
START=150
END=350

def study(z,scene,mode,schedule=SCHEDULE,only=None):
    assert scene in ('clear','loss') and mode in MODES
    assert len(schedule)==20 and min(schedule)>=0
    cfg=replace(standard('chain',mode if mode!='off' else 'inertial'),optical='il' if scene=='clear' else '')
    events=[]
    for when,at,s,c,obs in packets(z,cfg):
        assert at==s
        if c=='u':
            if only is not None and s!=only:continue
            when=s+schedule[(s-START)//10]
            if when>T:continue
        events.append((int(when),int(s),int(s),c,obs))
    events.sort(key=lambda q:q[:4])
    return cfg,events

def grouped(events):
    slots=defaultdict(list)
    for k,at,s,c,obs in events:
        assert at==s
        if c=='u':payload=obs.copy()
        else:payload=(obs[0].copy(),obs[1].copy(),obs[2],obs[3])
        slots[k].append(Packet(s,c,payload))
    return slots

def initial(z,w,cfg):return Receiver(w,cfg.hard,z.p0,z.v0,z.r0)
def guard():
    import sqrt_filter as sf
    from common import tr
    y,z=create('chain',n=3,root=6319)
    total=0;worst=0.;n_accept=0
    for scene in ('clear','loss'):
        for mode in ('gate','ranges'):
            cfg,events=study(z,scene,mode)
            # Include a deep out-of-order case. No update in the baseline consumes future data.
            assert any(s<t for (_,t,*_),(_,s,*_) in zip(events,events[1:]))
            arrivals=grouped(events)
            for w in WINDOWS:
                accepted=[e for e in events if e[0]-e[1]<=w]
                reference=replay(z,cfg,incoming=accepted)[0]
                r=initial(z,w,cfg)
                admitted=0
                for k in range(1,T+1):
                    x,d,n,_,_=r.tick(k,z.imu[k-1],arrivals[k])
                    assert n<=w and min(r.states)==max(0,k-w) and max(r.states)==k
                    assert len(r.imu)<=w and len(r.known)<=w
                    assert all(k-w<s<=k for s in r.known)
                    admitted+=sum(v=='admitted' for _,_,v in d)
                    for a,b in zip(x,reference[k-1]):
                        diff=float(np.max(abs(a-b)))
                        worst=max(worst,diff)
                        assert diff<=1e-11,(scene,mode,w,k,diff)
                    total+=1
                assert admitted==len(accepted)
                n_accept+=admitted
    print('Matched emitted batches',total,'draws per batch',len(z.p0),'packet inclusions',n_accept,'largest difference',worst)
    cfg=standard('chain','ranges')
    packet=Packet(1,'u',z.range_m[1])
    junk=[Packet(5,'u',None),Packet(-1,'i',None),Packet(0,'?',None)]
    for w in (0,1,2):
        a=initial(z,w,cfg);b=initial(z,w,cfg)
        for k in range(1,5):
            xs,dec,*_=a.tick(k,z.imu[k-1],junk+[packet,packet] if k==w+1 else ([packet] if k>w+1 else []))
            ys=b.tick(k,z.imu[k-1],[packet] if k==w+1 else [])[0]
            if k==w+1:assert [v for _,_,v in dec]==['future','malformed','malformed','admitted','duplicate']
            if k>w+1:assert dec==[(1,'u','over_age')]
            for u,v in zip(xs,ys):np.testing.assert_array_equal(u,v)
    print('Exact boundary works at ages 0, 10 and 20 ms. Malformed, duplicate, future and over-age packets leave state intact.')
if __name__=='__main__':guard()
