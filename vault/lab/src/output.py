"""Offline reference receiver for the proposed page 22 OSC contract. No socket is opened."""
from dataclasses import dataclass,replace
from pathlib import Path
import json,struct,math
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,folder,dump,norm,hit,TIP
def word(b):
    return b+b'\0'*(4-len(b)%4)
HEAD=word(b'/object/1/pose')+word(b',iiifffffffiiif')
PAYLOAD=struct.Struct('>iii7fiiif')
SIZE=len(HEAD)+PAYLOAD.size
@dataclass(frozen=True)
class Sample:
    sequence:int
    time_us:int
    tip:tuple
    xyzw:tuple
    valid:int
    trigger:int
    stroke:int
    quality:float
    def check(self):
        if not (0<=self.sequence<2**31 and 0<=self.time_us<2**31*1000000 and 0<=self.stroke<2**31):raise ValueError('domain')
        if self.valid not in (0,1) or self.trigger not in (0,1):raise ValueError('flag')
        if len(self.tip)!=3 or len(self.xyzw)!=4 or not all(math.isfinite(x) for x in (*self.tip,*self.xyzw,self.quality)):raise ValueError('number')
        if self.quality<0 and self.quality!=-1:raise ValueError('uncertainty')
        if abs(math.hypot(*self.xyzw)-1.)>.002:raise ValueError('rotation')
        return self
    def encode(self):
        self.check()
        s,u=divmod(self.time_us,1000000)
        return HEAD+PAYLOAD.pack(self.sequence,s,u,*self.tip,*self.xyzw,self.valid,self.trigger,self.stroke,self.quality)
    @classmethod
    def decode(cls,raw):
        if len(raw)!=SIZE or not raw.startswith(HEAD):raise ValueError('shape')
        i,s,u,*v=PAYLOAD.unpack_from(raw,len(HEAD))
        if not 0<=u<1000000:raise ValueError('subsecond')
        return cls(i,s*1000000+u,tuple(v[:3]),tuple(v[3:7]),*v[7:]).check()
    def geometry(self):
        d=Rotation.from_quat(self.xyzw).as_matrix()[:,1]
        p=np.array(self.tip)
        return p-.18*d,hit(p,d)
class Receiver:
    """Clock alignment and session isolation must be established outside this payload."""
    def __init__(self,age_us=40000):
        self.limit=age_us;self.segment=0;self.now=-1
        self.reset()
    def reset(self):
        self.sequence=-1;self.epoch=-1;self.active=None
    def tick(self,t):
        if t<self.now:raise ValueError('host clock reversed')
        self.now=t
        if self.active is not None and t-self.epoch>self.limit:
            self.active=None;return 'timeout'
        return 'idle'
    def read(self,raw,now):
        self.tick(now)
        try:s=Sample.decode(raw)
        except ValueError:
            self.active=None;return 'invalid_message',None
        if s.sequence<=self.sequence or s.time_us<=self.epoch:return 'old',None
        if not 0<=now-s.time_us<=self.limit:
            self.active=None;return 'stale',None
        if s.sequence!=self.sequence+1:self.active=None
        self.sequence=s.sequence;self.epoch=s.time_us
        cause=''
        if not s.valid:cause='invalid_pose'
        elif not s.trigger:cause='trigger_up'
        elif s.quality<0:cause='unknown_quality'
        elif s.quality>20:cause='uncertain'
        else:
            _,w=s.geometry()
            if not np.isfinite(w).all():cause='no_hit'
        if cause:
            self.active=None;return cause,None
        if self.active!=s.stroke:
            self.active=s.stroke;self.segment+=1;return 'start',w
        return 'append',w

def generate():
    out=folder('output');m=Receiver()
    known=Sample(42,12050000,(5.,5.18,1.5),(0.,0.,0.,1.),1,1,7,8.)
    (out/'example.osc').write_bytes(known.encode())
    f=pd.read_csv(RUN/'chain/ranges.csv')
    packets=pd.read_csv(RUN/'chain/ranges-packets.csv')
    latest={};rows=[];commands=[];previous=-999
    records=[];packets_out=[];deviations=[]
    for i,z in f.iterrows():
        k=int(z.time_ms)//10
        for p in packets[(packets.delivery_tick==k)&(packets.bit<4)].itertuples():
            previous=max(previous,p.capture_tick)
        age=10*(k-previous)
        quality=-1 if k==72 else float(z.tip_rms_mm)
        s=Sample(k,int(z.time_ms)*1000,tuple(z[['tip_m_x','tip_m_y','tip_m_z']]),tuple(z[['qx','qy','qz','qw']]),
                 int(previous>0 and age<=80),int(k>=20 and k<415 and k not in (130,131)),7+int(k>=132),quality)
        payload=s.encode();packets_out.append(payload)
        check=Sample.decode(payload)
        c,w=check.geometry()
        deviations.append([norm(c-z[['p_m_x','p_m_y','p_m_z']].values),norm(w-z[['wall_m_u','wall_m_v']].values)])
        now=s.time_us+2000
        idle=m.tick(now)
        if idle=='timeout':commands.append([now,'timeout',k,0])
        if 100<=k<109:status='dropped';pt=None
        else:
            status,pt=m.read(payload,now)
            if k in (51,77):
                control='duplicate' if k==51 else 'out_of_order'
                retry,got=m.read(packets_out[-1 if k==51 else -3],now+1000)
                assert retry=='old' and got is None
                commands.append([now+1000,control,k,0])
        if status=='start':commands.append([now,'start',k,m.segment])
        rows.append([k,int(z.time_ms),now,age if previous>0 else None,s.valid,s.trigger,s.stroke,quality,idle,status,m.segment if pt is not None else 0,
                    *(pt if pt is not None else [np.nan,np.nan])])
    with (out/'poses.oscstream').open('wb') as fd:
        for pkt in packets_out:
            fd.write(struct.pack('>i',len(pkt)));fd.write(pkt)
    df=pd.DataFrame(rows,columns='index time_ms host_us optical_age_ms valid trigger stroke rms_mm watchdog event segment wall_x_m wall_z_m'.split())
    df.to_csv(out/'receiver.csv',index=False)
    pd.DataFrame(sorted(commands),columns=['host_us','event','tick','segment']).to_csv(out/'transitions.csv',index=False)
    active=df[df.segment>0]
    assert (active.groupby('segment')['index'].agg(lambda x:(np.diff(x)==1).all())).all()
    assert not len(active.query('valid==0 or trigger==0 or rms_mm<0 or rms_mm>20'))
    assert (df.watchdog=='timeout').sum()==1 and (df.event=='unknown_quality').sum()==1
    assert df.loc[df['index']==109,'event'].item()=='start'
    metrics=dict(profile='Offline replay of draw zero with scripted faults and 2 ms transport. Device and host use the same synthetic epoch.',
        address='/object/1/pose',types=HEAD[16:].rstrip(b'\0').decode(),length=SIZE,frames=len(df),drawn=len(active),
        segments=m.segment,by_event=df.event.value_counts().to_dict(),pulse_age_ms=80,timeout_ms=40,
        trigger='down for 20..414 except 130 and 131. Unknown quality at 72, dropped 100..108, duplicate 51, old copy of 75 at 77.',
        centre_wall_roundtrip_um=1e6*np.max(deviations,axis=0))
    dump(out/'audit.json',metrics);print(metrics)
if __name__=='__main__':generate()
