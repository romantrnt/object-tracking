"""A device-keyed pose stream, version 2. Testable with the Python standard library.
Observations use an independently bound identity. JSON Lines is an example transport.
"""
import json,math,re
IDS=('OT-17','OT-42')  # synthetic registered IDs, not indices
VERS='object-tracking/2'
LIVE=30_000
BRIDGE=80_000
TTL=30_000
LEVER=.18
MAX_INT=2**53-1
LABEL=re.compile('[A-Z0-9][A-Z0-9_-]{0,31}')
FIELDS={'schema','device_id','visit','seq','pose_us','optical_us','status','reason','valid',
        'centre_m','xyzw','tip_m','axis','wall_xz_m','trigger','stroke'}
FLAGS=('centre','attitude','tip','axis','wall')
def valid_id(k):return isinstance(k,str) and LABEL.fullmatch(k) is not None
def integer(x):return type(x) is int and 0<=x<=MAX_INT
def vector(x,n):
    return type(x) is list and len(x)==n and all(type(t) in (float,int) and math.isfinite(t) for t in x)
def require(ok,why):
    if not ok:raise ValueError(why)
def ray(centre,q):
    # Rotate body +Y into room axes and advance the calibrated lever before intersecting y=10 m.
    x,y,z,w=q
    axis=[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)]
    tip=[p+LEVER*u for p,u in zip(centre,axis)]
    if axis[1]<=1e-8:return tip,axis,None
    s=(10.-tip[1])/axis[1]
    hit=[tip[i]+s*axis[i] for i in (0,2)]
    if s<=0 or not (0<=hit[0]<=10 and 0<=hit[1]<=3):hit=None
    return tip,axis,hit
def make(device_id,visit,seq,t_us,o_us,*,centre=None,q=None,reason=None,trigger=False,stroke=0):
    """Only a complete estimate with fresh evidence can carry numerical geometry."""
    status='unavailable'
    if reason is None:
        if o_us is None:reason='acquiring'
        elif o_us>t_us:raise ValueError('future evidence')
        elif t_us-o_us>BRIDGE:reason='expired'
        elif t_us-o_us>LIVE:status='predicted';reason='coasting'
        else:status='current';reason='observed'
    ok=status!='unavailable'
    if ok:
        centre=[float(z) for z in centre];q=[float(z) for z in q]
        tip,axis,hit=ray(centre,q)
    else:centre=q=tip=axis=hit=None
    return validate(dict(schema=VERS,device_id=device_id,visit=visit,seq=seq,pose_us=t_us,optical_us=o_us,
        status=status,reason=reason,valid=dict(zip(FLAGS,[ok]*4+[hit is not None])),
        centre_m=centre,xyzw=q,tip_m=tip,axis=axis,wall_xz_m=hit,trigger=trigger,stroke=stroke))
def validate(d):
    require(type(d) is dict and set(d)==FIELDS and d['schema']==VERS,'schema')
    require(valid_id(d['device_id']),'device_id')
    require(all(integer(d[k]) for k in ('seq','visit','pose_us','stroke')),'integer')
    require(type(d['trigger']) is bool,'trigger')
    require(d['optical_us'] is None or (integer(d['optical_us']) and d['optical_us']<=d['pose_us']),'evidence time')
    status=d['status'];ok=status!='unavailable';hit=d['wall_xz_m']
    require(type(d['valid']) is dict and set(d['valid'])==set(FLAGS),'validity')
    require(all(d['valid'][k] is v for k,v in zip(FLAGS,[ok]*4+[hit is not None])),'validity')
    if ok:
        require(d['visit']>0 and d['optical_us'] is not None,'no active visit or optical reference')
        age=d['pose_us']-d['optical_us']
        require((status=='current' and age<=LIVE and d['reason']=='observed') or
                (status=='predicted' and LIVE<age<=BRIDGE and d['reason']=='coasting'),'status or age')
        c,q=d['centre_m'],d['xyzw']
        require(vector(c,3) and vector(q,4) and abs(math.hypot(*q)-1.)<1e-7,'pose')
        for key,expect in zip(('tip_m','axis','wall_xz_m'),ray(c,q)):
            v=d[key]
            require((v is None) if expect is None else vector(v,len(expect)) and math.dist(v,expect)<1e-7,key)
    else:
        require(d['reason'] in ('absent','acquiring','expired','uncertain','discontinuous','timeout','late','quarantined'),'reason')
        require(all(d[k] is None for k in ('centre_m','xyzw','tip_m','axis','wall_xz_m')),'stale geometry')
    return d
def encode(d):
    return json.dumps(validate(d),allow_nan=False,sort_keys=True,separators=(',',':')).encode('utf8')+b'\n'
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError('duplicate key')
        d[k]=v
    return d
def decode(b):
    require(type(b) is bytes and 0<len(b)<=4096 and b.endswith(b'\n') and b.count(b'\n')==1,'framing')
    return validate(json.loads(b.decode('utf8'),object_pairs_hook=unique))
class Lane:
    def __init__(self):
        self.closed=True;self.visit=0;self.start=0;self.seq=-1;self.pose=-1;self.evidence=-1
        self.active=None;self.last=None;self.segments=0
    def begin(self,visit,start):
        require(integer(start) and start>self.pose and start>=self.start and integer(visit) and visit>self.visit,'visit')
        self.closed=False;self.visit=visit;self.start=start;self.seq=-1;self.active=None;self.last=None;self.evidence=-1
    def tick(self,now):
        if self.last is not None:
            age_limit={'current':LIVE,'predicted':BRIDGE}.get(self.last['status'])
            if now-self.pose>TTL or (age_limit is not None and now-self.last['optical_us']>age_limit):
                self.active=None;self.last=None
    def accept(self,d,now):
        # Never infer a binding from the first pose or advance a generation from a data packet.
        if d['visit']!=self.visit:return 'wrong_visit'
        if self.closed and d['reason']!='absent':return 'closed_visit'
        if d['seq']<=self.seq or d['pose_us']<=self.pose or d['pose_us']<self.start:return 'old'
        if not 0<=now-d['pose_us']<=TTL:return 'time'
        cap=d['optical_us']
        if cap is not None and (cap<self.start or cap<self.evidence):return 'old_evidence'
        if d['seq']!=self.seq+1 or now-self.pose>TTL:self.active=None
        self.seq=d['seq'];self.pose=d['pose_us'];self.last=d
        if cap is not None:self.evidence=cap
        if d['reason']=='absent':self.closed=True
        self.tick(now)
        if self.last is None:return 'late'
        if d['status']!='current' or not d['trigger'] or not d['valid']['wall']:
            self.active=None;return 'hold'
        if self.active!=d['stroke']:
            self.active=d['stroke'];self.segments+=1;return 'start'
        return 'append'
class Sink:
    """The control plane binds visits. Route and identity are checked before state mutation."""
    def __init__(self,registered=IDS):
        ids=list(registered)
        require(len(set(ids))==len(ids)>0 and all(valid_id(i) for i in ids),'registration')
        self.lanes={k:Lane() for k in ids}
        self.now=-1
    def advance(self,t):
        require(integer(t) and t>=self.now,'time reversal')
        self.now=t
        # Do not expire another lane between same-time deliveries. A view is a request for that lane.
    def begin(self,device,visit,t):
        self.advance(t)
        self.lanes[device].begin(visit,t)
    def receive(self,route,raw,now):
        self.advance(now)
        if route not in self.lanes:return 'unknown'
        try:d=decode(raw)
        except (ValueError,OverflowError,TypeError,RecursionError):return 'invalid'
        if route!=d['device_id']:return 'wrong_device'
        return self.lanes[route].accept(d,now)
    def view(self,device,t):
        self.advance(t)
        lane=self.lanes[device]
        lane.tick(t)
        d=lane.last
        if d is None:return dict(device_id=device,visit=lane.visit,status='unavailable',reason='timeout',pose=None)
        return dict(device_id=device,visit=lane.visit,status=d['status'],reason=d['reason'],
                    pose=d if d['status']!='unavailable' else None)
