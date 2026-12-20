"""A strictly bounded causal receiver. No access to a packet before admission, no truth argument."""
from dataclasses import dataclass
import numpy as np
from common import NODES,TIP,hit
import sqrt_filter as sf

@dataclass(frozen=True,slots=True)
class Packet:
    capture:int
    channel:str
    payload:object

class Receiver:
    """At entry to tick k retain posterior k-1-W up to k-1 inclusive, for W integral ticks.
    The oldest acceptable capture is k-W. One earlier posterior is needed to insert it.
    Only tick(), not the external logger, holds data needed to revise the current pose.
    """
    __slots__=('w','k','hard','last_optical','last_radio','states','imu','known')
    def __init__(self,w,hard,p0,v0,r0):
        if type(w)!=int or w<0:raise ValueError('nonnegative integral tick window required')
        self.w,self.k,self.hard=w,0,hard
        self.last_optical=self.last_radio=None
        self.states={0:sf.initialize(p0.copy(),v0.copy(),r0.copy())}
        self.imu={}
        self.known={}
    def tick(self,k,imu,arrivals):
        if k!=self.k+1:raise ValueError('missing or repeated inertial tick')
        self.k=k
        self.imu[k]=imu.copy()
        self.known[k]={}
        first=k
        verdict=[]
        for packet in arrivals:
            s,c=packet.capture,packet.channel
            if type(s)!=int or c not in ('i','l','u') or s<1:reason='malformed'
            elif s>k:reason='future'
            elif k-s>self.w:reason='over_age'
            elif c in self.known[s]:reason='duplicate'
            else:
                # Decoded packet payloads are independent owned arrays, never a view into future storage.
                self.known[s][c]=packet
                first=min(first,s)
                if c=='u':self.last_radio=max(self.last_radio or 0,s)
                else:self.last_optical=max(self.last_optical or 0,s)
                reason='admitted'
            verdict.append((s,c,reason))
        x=self.states[first-1]
        nr=0
        gate={}  # reports for the present replay only
        for j in range(first,k+1):
            u=self.imu[j]
            x=sf.predict(x,u[:,:3],u[:,3:])
            for channel,packet in sorted(self.known[j].items()):
                if channel=='u':
                    rejected=np.zeros(len(u),np.int16)
                    for a,anchor in enumerate(NODES):
                        x,_,r=sf.ranging(x,packet.payload[:,a],anchor,gate=self.hard)
                        nr+=1
                        rejected+=r
                    gate[j]=rejected
                else:
                    x=sf.optical(x,*packet.payload)
            self.states[j]=x
        oldest=k-self.w
        if oldest>0:
            del self.states[oldest-1],self.imu[oldest],self.known[oldest]
        assert len(self.states)==1+min(k,self.w) and len(self.known)==len(self.imu)==min(k,self.w)
        return x,verdict,k-first,nr,gate

def render(x,imu):
    """Prediction at the labelled +30 ms strobe, using only the latest angular rate."""
    r=x.r@sf.rot_jac(.030*(imu[:,3:]-x.bg))[0]
    uv=hit(x.p+.030*x.v+r@TIP,r[...,1])
    return x.tip(),x.tip_sd(),uv
