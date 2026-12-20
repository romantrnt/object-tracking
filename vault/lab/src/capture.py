"""A sensor-only MCAP contract. Publish time is simulated immediate sensor publication at capture.
Log time is host receipt. Both clocks are relative to the same synthetic epoch, in ns.
"""
from pathlib import Path
import json
from dataclasses import replace,asdict
from collections import Counter
from types import SimpleNamespace
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from mcap.writer import Writer
from mcap.reader import make_reader
from common import RUN,folder,dump,sha
from navigation import standard,packets,replay,Plan
from synthetic import Sensors
TICK=10_000_000
SPEC={
    'initial':['p_x_m','p_y_m','p_z_m','v_x_mps','v_y_mps','v_z_mps','qx','qy','qz','qw'],
    'imu':['fx_mps2','fy_mps2','fz_mps2','wx_radps','wy_radps','wz_radps'],
    'i':['x_m','y_m','z_m','qx','qy','qz','qw'],
    'l':['x_m','y_m','z_m','qx','qy','qz','qw'],
    'u':[f'N{k}_m' for k in range(1,10)]}
NAMES={'initial':'prior','imu':'imu','i':'ir','l':'lighthouse','u':'uwb'}
def encode(obj):return json.dumps(obj,allow_nan=False,separators=(',',':')).encode()
def check(value,note):
    if not value:raise ValueError(note)
def sources(case):
    if case=='rail':
        src=np.load(RUN/'transfer/rig-sensors.npz')
        fields={k:src['ir_pixels' if k=='ir' else k] for k in Sensors.__annotations__}
        cfg=next(z['plan'] for z in json.loads((RUN/'transfer/setup.json').read_text())['plans'] if z['plan']['mode']=='pixels_ranges')
        plan=Plan(**cfg)
    else:
        raw=np.load(RUN/'raw/chain_sensors.npz')
        fields={k:raw[k] for k in ['imu','p0','v0','r0']}
        for key in ['ir','lh','range_m']:
            fields[key]=np.full((421,*raw[key].shape[1:]),np.nan)
            fields[key][raw[key+'_capture_ms']//10]=raw[key]
        plan=standard('chain','ranges')
        if case=='jitter':plan=replace(plan,jitter_seed=2477)
    z=Sensors(**{k:(v[:1] if k in ['p0','v0','r0'] else v[:,:1]) for k,v in fields.items()})
    return z,plan

def write(file,z,plan):
    raw=[(0,0,'initial',np.r_[z.p0[0],z.v0[0],Rotation.from_matrix(z.r0[0]).as_quat()])]
    raw.extend((k,k,'imu',u[0]) for k,u in enumerate(z.imu,1))
    for d,at,k,name,obs in packets(z,plan):
        assert at==k
        if name=='u':v=obs[0]
        else:v=(z.ir if name=='i' else z.lh)[k,0]
        raw.append((d,k,name,v))
    with file.open('wb') as stream:
        w=Writer(stream,enable_data_crcs=True,chunk_size=32768)
        w.start()
        w.add_metadata('study',{'run':RUN.name,'draw':'0','case':file.stem,'synthetic':'yes','timing':'capture=publish_time, host receipt=log_time, ns since start','plan':json.dumps(asdict(plan))})
        channels={}
        for key,fields in SPEC.items():
            schema={'type':'object','properties':{n:{'type':'number'} for n in fields},'required':fields,'additionalProperties':False}
            s=w.register_schema('tracking_'+NAMES[key],'jsonschema',encode(schema))
            channels[key]=w.register_channel('/tracking/'+NAMES[key],'json',s,{'sequence':'capture tick, 10 ms per tick','frame':'body IMU, world translation, body-to-world xyzw'})
        for d,k,kind,v in sorted(raw,key=lambda r:r[:3]):
            assert len(v)==len(SPEC[kind])
            w.add_message(channels[kind],int(d)*TICK,encode(dict(zip(SPEC[kind],map(float,v)))),int(k)*TICK,int(k))
        w.finish()

def records(file):
    reverse={'/tracking/'+n:k for k,n in NAMES.items()}
    with Path(file).open('rb') as stream:
        reader=make_reader(stream,validate_crcs=True)
        meta=next(reader.iter_metadata()).metadata
        check(meta['synthetic']=='yes','Reader is for documented synthetic captures only')
        cfg=Plan(**json.loads(meta['plan']))
        rows=[]
        for schema,ch,msg in reader.iter_messages(log_time_order=True):
            check(ch.topic in reverse and ch.message_encoding=='json','Unknown stream')
            key=reverse[ch.topic]
            check(msg.publish_time%TICK==0 and msg.log_time%TICK==0,'Off-grid timestamp')
            k,d=msg.publish_time//TICK,msg.log_time//TICK
            check(msg.sequence==k,'Timestamp and sequence disagree')
            obj=json.loads(msg.data)
            check(set(obj)==set(SPEC[key]),'Payload fields')
            rows.append((d,k,key,np.array([obj[n] for n in SPEC[key]],float)))
    return rows,cfg
def decode(rows,cfg):
    seen=set();prior=None;imu={};messages=[];last=-1
    for d,k,key,x in rows:
        check(d>=k>=0 and d>=last,'Noncausal receipt order')
        check((k,key) not in seen,'Duplicate epoch')
        check(key in SPEC and x.shape==(len(SPEC[key]),) and np.isfinite(x).all(),'Invalid payload')
        seen.add((k,key));last=d
        if key in ('initial','i','l'):check(abs(np.linalg.norm(x[-4:])-1)<1e-7,'Quaternion norm')
        if key=='initial':
            check(k==d==0,'Initial epoch')
            prior=(x[None,:3],x[None,3:6],Rotation.from_quat(x[None,6:]).as_matrix())
        elif key=='imu':
            check(k==d and k>0,'IMU interval')
            imu[k]=x
        else:
            check(k>0,'External stream at zero')
            if key=='u':
                check((x>0).all(),'Range must be positive')
                obs=x[None]
            else:
                noise=(cfg.ir_factor or cfg.ir_sd or .004,cfg.ir_deg or .18) if key=='i' else (.007,.30)
                obs=(x[None,:3],Rotation.from_quat(x[None,3:]).as_matrix(),*noise)
            messages.append((d,k,k,key,obs))
    check(prior is not None and set(imu)==set(range(1,421)),'Missing IMU epoch or prior')
    check(last==420,'Capture extends beyond the trial')
    z=SimpleNamespace(p0=prior[0],v0=prior[1],r0=prior[2],imu=np.stack([imu[i] for i in range(1,421)])[:,None])
    return z,sorted(messages,key=lambda r:r[:4])
def play(file):
    rows,plan=records(file)
    z,msg=decode(rows,plan)
    return replay(z,plan,incoming=msg),rows
def compare(expected,obtained):
    a=expected[0];b=obtained[0]
    assert len(a)==len(b)==420
    delta={}
    for j,key in enumerate(a[0]._fields):
        x=np.stack([p[j] for p in a]);y=np.stack([p[j] for p in b])
        if key=='root':x=x@x.swapaxes(-1,-2);y=y@y.swapaxes(-1,-2);key='covariance'
        delta[key]=np.max(abs(x-y))
        np.testing.assert_allclose(x,y,rtol=0,atol=1.e-10)
    for key in (1,2,4):np.testing.assert_array_equal(expected[key],obtained[key])
    assert expected[5]==obtained[5]
    return delta
def run():
    out=folder('mcap');report=[]
    for case in ['chain','rail','jitter']:
        z,plan=sources(case)
        expected=replay(z,plan)
        file=out/(case+'.mcap')
        write(file,z,plan)
        received,rows=play(file)
        delta=compare(expected,received)
        counts=Counter(i[2] for i in rows)
        inv={key:int((np.diff([c for _,c,k,_ in rows if k==key])<0).sum()) for key in SPEC}
        if case=='jitter':assert sum(inv.values())>0
        index=pd.DataFrame([[d*10,c*10,NAMES[k],(d-c)*10] for d,c,k,_ in rows],columns='arrival_ms capture_ms stream lag_ms'.split())
        index.to_csv(out/(case+'-ledger.csv'),index=False)
        tip=np.array([s.tip()[0] for s in received[0]])
        if case=='chain':
            existing=pd.read_csv(RUN/'chain/ranges.csv')
            np.testing.assert_allclose(tip,existing[['tip_m_x','tip_m_y','tip_m_z']].values,atol=1e-10,rtol=0)
        if case=='rail':
            np.testing.assert_allclose(tip,np.load(RUN/'transfer/pixels_ranges.npz')['tip_m'],atol=1e-10,rtol=0)
        np.savez_compressed(out/(case+'-emissions.npz'),tip_m=tip,delivered=received[1],replay_depth=received[4])
        report.append(dict(file=file.name,sha256=sha(file),bytes=file.stat().st_size,counts=counts,events=len(rows),
            same_stream_reversals=inv,max_differences=delta,emissions=len(tip)))
        print(case,len(rows),counts,inv,max(delta.values()))
    dump(out/'audit.json',report)
if __name__=='__main__':run()
