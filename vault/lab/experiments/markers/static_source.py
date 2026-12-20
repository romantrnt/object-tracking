"""Cache the TUM VI stationary IMU file losslessly in blocks, hashing the reassembled stream.
D. Schubert et al., The TUM VI Benchmark for Evaluating Visual-Inertial Odometry, IROS 2018.
Data CC BY 4.0. The public lab includes measurements derived from this file, not the binary recording.
"""
from common import ROOT,sha,dump,get
from tum_fetch import ATTRIBUTION
from urllib.request import Request,urlopen
import io,hashlib,time,zlib,shutil,sys
import numpy as np
N=79964381
HEADER=80
TOTAL=HEADER+N*64
CHUNK=1048576
URL='https://cvg.cit.tum.de/tumvi/imu_static/dataset-calib-imu-static2.npy'
MD5='a1c62269c620a77b7c4b902887a26f54'
DATA=ROOT/'library'/'datasets'/'TUM-VI'/'static2'
def fetch(start,end):
    for trial in range(5):
        try:
            with urlopen(Request(URL,headers={'Range':f'bytes={start}-{end-1}','Accept-Encoding':'identity'}),timeout=100) as r:
                if r.status!=206 or r.headers.get('Content-Range')!=f'bytes {start}-{end-1}/{TOTAL}':raise ValueError('HTTP byte range mismatch')
                b=r.read(end-start+1)
                if len(b)!=end-start:raise ValueError('short read')
                return b
        except Exception as exc:
            print(start,type(exc).__name__,flush=True)
            if trial==4:raise
            time.sleep(2**trial)
def cached_range(lo,n,p):
    # Some servers deliver an occasional range a few KiB at a time. Preserve partial
    # reads across reconnects. Only promote a complete, exactly addressed block.
    start=HEADER+lo*64;end=start+n*64
    part=p.with_suffix('.bytes')
    if part.exists() and part.stat().st_size>n*64:raise ValueError('oversized input')
    failures=0
    while (at:=start+(part.stat().st_size if part.exists() else 0))<end:
        request=Request(URL,headers={'Range':f'bytes={at}-{end-1}','Accept-Encoding':'identity'})
        tick=time.monotonic()
        try:
            with urlopen(request,timeout=40) as r:
                if r.status!=206 or r.headers.get('Content-Range')!=f'bytes {at}-{end-1}/{TOTAL}':raise ValueError('HTTP byte range mismatch')
                with part.open('ab') as f:
                    while f.tell()<n*64:
                        piece=r.read1(min(262144,n*64-f.tell()))
                        if not piece:raise ValueError('short response')
                        f.write(piece)
                        if time.monotonic()-tick>75 and start+f.tell()-at<1048576:break
        except (OSError,ValueError) as exc:
            print(at,type(exc).__name__,flush=True)
            failures+=1
            if failures>=6:raise
            time.sleep(min(20,2**failures))
        new_size=part.stat().st_size if part.exists() else 0
        if start+new_size>at:failures=0
        print(p.name,new_size,'/',n*64,'interval s',round(time.monotonic()-tick,2),flush=True)
    b=part.read_bytes()
    assert len(b)==n*64
    return b
def decode(p,n):
    # Transpose the byte lanes before compression. The conversion back to rows is exact.
    raw=zlib.decompress(p.read_bytes())
    assert len(raw)==n*64
    return np.frombuffer(raw,'u1').reshape(64,n).T.copy().view('<f8').reshape(n,8)
def put(p,b):
    tmp=p.with_suffix(p.suffix+'.partial')
    tmp.write_bytes(b);tmp.replace(p)
def blocks():
    for lo in range(0,N,CHUNK):
        yield lo,min(CHUNK,N-lo),DATA/('block-%03d.z'%(lo//CHUNK))
def download():
    assert __debug__
    DATA.mkdir(parents=True,exist_ok=True)
    path=DATA/'header'
    if not path.exists():put(path,fetch(0,HEADER))
    header=path.read_bytes();f=io.BytesIO(header)
    assert np.lib.format.read_magic(f)==(1,0)
    shape,fortran,dtype=np.lib.format.read_array_header_1_0(f)
    assert f.tell()==len(header)==HEADER and shape==(N,8) and not fortran and dtype==np.dtype('<f8')
    md=hashlib.md5(header);s=hashlib.sha256(header)
    start=time.monotonic();manifest={}
    for lo,n,p in blocks():
        if not p.exists():
            if shutil.disk_usage(DATA).free<4_000_000_000:raise OSError('insufficient free space')
            b=cached_range(lo,n,p)
            u=np.frombuffer(b,'u1').reshape(n,64)
            put(p,zlib.compress(u.T.copy(),1))
            x=decode(p,n)
            assert x.tobytes()==b
            p.with_suffix(".bytes").unlink()
            del b,u
        else:x=decode(p,n)
        assert np.isfinite(x).all()
        s.update(x);md.update(x)
        manifest[p.name]=dict(first=lo,count=n,bytes=p.stat().st_size,raw_sha256=hashlib.sha256(x).hexdigest())
        print(p.name,lo+n,round(x[-1,0],4),'s',p.stat().st_size,'bytes',round(time.monotonic()-start,1),'elapsed',flush=True)
    if md.hexdigest()!=MD5:raise ValueError('TUM VI publisher checksum differs')
    report=dict(source=URL,attribution=ATTRIBUTION,md5=MD5,sha256=s.hexdigest(),size=TOTAL,shape=shape,blocks=manifest)
    dump(DATA/'verified.json',report)
    print('Reassembled',TOTAL,s.hexdigest(),'cached',sum(x['bytes'] for x in manifest.values()),flush=True)
if __name__=='__main__':download()
