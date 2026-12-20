"""Stream ESPARGOS-0007 V1 (Euchner et al., DOI 10.18419/DARUS-4973, CC BY 4.0).
The code checks both masked CRC32C checksums, tensor types and file digests.
Uses the official compiled TensorFlow schema. No inference package, no device access.
"""
from common import *
import sys,struct
import pandas as pd
sys.path.insert(0,str(ROOT/'.runtime/ot-record'))
from tensorflow.core.example.example_pb2 import Example
from tensorflow.core.framework.tensor_pb2 import TensorProto
from google_crc32c import value

LIB=ROOT/'library/datasets/Passive'
SPEC=get(LIB/'spec.json')
META=get(LIB/'record.json')['data']['latestVersion']
DOI='10.18419/DARUS-4973'
assert META['versionNumber']==1 and META['license']['name']=='CC BY 4.0'
FILES={d['dataFile']['id']:d['dataFile'] for d in META['files']}
TX={bytes.fromhex(s['mac'].replace(':','')):i for i,s in enumerate(SPEC['transmitters'])}
IDS={'nw':378521,'sw':378522,'still':378524,'circle':378525,'walk':378523,'empty':378511,'robot':378526}
HUMAN=list(IDS)[:5]
def path_for(key):
    rec=FILES[IDS[key]]
    name=rec['filename']
    assert name==Path(name).name
    return LIB/name
def verify(path,rec):
    assert rec['checksum']['type']=='MD5'
    assert path.stat().st_size==rec['filesize']
    a=hashlib.md5(usedforsecurity=False)
    b=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):
            a.update(block); b.update(block)
    assert a.hexdigest()==rec['checksum']['value']
    return b.hexdigest()
def crc(data):
    r=value(data)
    return (((r>>15)|(r<<17))+0xa282ead8)&0xffffffff
def frames(path):
    with path.open('rb') as stream:
        while b:=stream.read(12):
            n,c=struct.unpack('<QI',b)
            if n>65536 or c!=crc(b[:8]):raise ValueError('Length or header CRC')
            raw=stream.read(n)
            if len(raw)!=n or crc(raw)!=struct.unpack('<I',stream.read(4))[0]:
                raise ValueError('Truncated or corrupt payload')
            yield raw
def packets(key):
    for raw in frames(path_for(key)):
        d=Example.FromString(raw).features.feature
        def obj(k):
            if k not in d:raise KeyError(k)
            return TensorProto.FromString(d[k].bytes_list.value[0])
        def unpack(k,ty,dtype,shape):
            tt=obj(k)
            if tt.dtype!=ty or tuple(q.size for q in tt.tensor_shape.dim)!=shape:raise ValueError(k)
            return np.frombuffer(tt.tensor_content,dtype=dtype).reshape(shape)
        mac=obj('mac')
        assert mac.dtype==7 and len(mac.string_val)==1
        tx=TX.get(mac.string_val[0],-1)
        assert ('pos' in d)==(key!='empty')
        p=np.full(3,np.nan) if key=='empty' else unpack('pos',2,'<f8',(3,))
        yield float(unpack('time',2,'<f8',())),tx,p,unpack('rssi',1,'<f4',(4,2,4)),unpack('csi',8,'<c8',(4,2,4,53))
def blocks(key,n=512):
    buf=[]
    for row in packets(key):
        buf.append(row)
        if len(buf)==n:
            yield tuple(map(np.asarray,zip(*buf)))
            buf=[]
    if buf:yield tuple(map(np.asarray,zip(*buf)))
def table(key):
    path=path_for(key); rec=FILES[IDS[key]]
    sha256=verify(path,rec)
    rows=[]
    for t,tx,p,r,h in blocks(key):
        valid=np.isfinite(r).all((1,2,3))&np.isfinite(h).all((1,2,3,4))
        rms=np.sqrt(np.mean(np.abs(h)**2,axis=(1,2,3,4)))
        zero=(np.abs(h).max(axis=-1)==0).sum((1,2,3))
        assert np.isfinite(t).all() and (np.isnan(p).all() if key=='empty' else np.isfinite(p).all())
        rows.append(pd.DataFrame(dict(t=t,tx=tx,x=p[:,0],y=p[:,1],z=p[:,2],valid=valid,
          zero=zero,rssi_db=r.mean((1,2,3)),rms=rms)))
    f=pd.concat(rows,ignore_index=True)
    dt=np.diff(f.t)
    f.t-=f.t.min()
    f['used']=f.valid&(f.zero==0)&(f.tx>=0)
    data=dict(key=key,file=path.name,id=IDS[key],sha256=sha256,bytes=path.stat().st_size,records=len(f),
      unknown=int((f.tx<0).sum()),zero_rows=int((f.zero>0).sum()),usable=int(f.used.sum()),
      out_of_order=int((dt<0).sum()),duplicates=f.t.duplicated().sum(),
      span_s=f.t.max(),hz=len(f)/f.t.max(),gap_max_ms=1e3*np.diff(np.sort(f.t)).max(),
      min_db=f.rssi_db.min(),max_db=f.rssi_db.max(),rms=f.rms.median(),**{f'tx{i}':(f.tx==i).sum() for i in range(4)})
    if key!='empty':
        for col in 'xyz':data[col+'_min']=f[col].min();data[col+'_max']=f[col].max()
    return f,data
def main(args):
    rows=[]
    out=folder('passive')
    spec_hash=verify(LIB/'spec.json',FILES[378510])
    for key in (args or IDS):
        f,data=table(key)
        f.to_csv(out/f'{key}-packets.csv',float_format='%.13g',index=False)
        rows.append(data)
        print(key,data['records'],data['usable'],round(data['span_s'],4),data['out_of_order'],data['duplicates'],flush=True)
    a=pd.DataFrame(rows)
    if args and (out/'records.csv').exists():
        previous=pd.read_csv(out/'records.csv')
        a=pd.concat([previous[~previous.key.isin(a.key)],a],ignore_index=True)
    a.to_csv(out/'records.csv',float_format='%.12g',index=False)
    print(a.drop(columns=['file','sha256','bytes','id']).round(3).to_string(index=False))
    dump(out/'record.json',dict(doi=DOI,credit='F. Euchner, D. Kellner, P. Stephan, S. ten Brink (2025). ESPARGOS-0007 V1, CC BY 4.0. Parsed and aggregated independently.',
        spec_sha256=spec_hash,channels=SPEC['frequency'],bandwidth=SPEC['bandwidth'],shape=[4,2,4,53],
        variants={k:q['description'] for k,q in SPEC['configuration']['variants'].items()},
        axes='seconds from earliest packet, array, row, column, LLTF index. Original xyz in metres from the passive prism. No position in empty.'))
if __name__=='__main__':main(sys.argv[1:])
