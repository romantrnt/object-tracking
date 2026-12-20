"""Read selected CSV members, never images or executables. Figshare+ 28386041 v1, CC BY 4.0."""
import sys,io,json,zipfile,re,hashlib,functools,os,time,gzip
from pathlib import Path
import requests
HERE=Path(__file__).resolve().parent
CAT=json.loads((HERE/'miluv-record.json').read_text())
class Window(io.RawIOBase):
    def __init__(self,entry):
        self.entry=entry
        self.n=entry['size']
        self.i=0;self.loaded=0;self.prefetch=None
        self.session=requests.Session()
    def seekable(self):return True
    def readable(self):return True
    def seek(self,i,whence=0):
        j=(0,self.i,self.n)[whence]+i
        if j<0:raise OSError('seek before beginning')
        self.i=j
        return self.i
    def tell(self):return self.i
    @functools.lru_cache(maxsize=12)
    def block(self,lo,hi):
        assert 0<=lo<hi<=self.n and hi-lo<=8*(1<<20)
        target='https://ndownloader.figshare.com/files/'+str(self.entry['id'])
        assert self.entry['download_url']==target
        for j in range(5):
            try:
                with self.session.get(target,headers={'Range':f'bytes={lo}-{hi-1}','Accept-Encoding':'identity'},stream=True,timeout=(18,90)) as r:
                    if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {lo}-{hi-1}/{self.n}':
                        print('HTTP',r.status_code,r.headers.get('Content-Range'),r.headers.get('Content-Length'),flush=True)
                        raise OSError('requested range missing')
                    b=b''.join(r.iter_content(1024*256))
                    if len(b)==hi-lo:
                        self.loaded+=len(b)
                        return b
            except (requests.RequestException,OSError) as e:
                print('retry',j,type(e).__name__,flush=True)
                if j<4:time.sleep(.6*(1+j))
        raise OSError('Range service unavailable for the selected file')
    def read(self,n=-1):
        j=min(self.i+n,self.n) if n>=0 else self.n
        if j<=self.i:return b''
        assert j-self.i<256*(1<<20)
        start=self.i;self.i=j
        if self.prefetch:
            offset,buf=self.prefetch
            if offset<=start and j<=offset+len(buf):return buf[start-offset:j-offset]
        if self.n-start<=1<<20:return self.block(self.n-(1<<20),self.n)[start-self.n+(1<<20):j-self.n+(1<<20)]
        return b''.join(self.block(i,min(j,i+(4<<20))) for i in range(start,j,4<<20))
def survey(row):
    s=Window(row)
    with zipfile.ZipFile(s) as z:
        csv={q.filename:{'size':q.file_size,'crc32':f'{q.CRC:08x}','compressed':q.compress_size} for q in z.infolist() if q.filename.lower().endswith(('.csv','.yaml','.yml','.txt','.json'))}
        print(row['name'],len(z.infolist()),'members, CSV/yaml/txt/json',len(csv),'read',s.loaded,flush=True)
        print('Examples',list(csv)[:4])
        (HERE/(row['name']+'.index.json')).write_text(json.dumps(csv,indent=2)+'\n')

def obtain(row):
    s=Window(row)
    out=HERE/row['name'][:-4]
    d={}
    with zipfile.ZipFile(s) as z:
        for q in z.infolist():
            key=q.filename
            if not re.fullmatch(re.escape(out.name)+r'/(ifo00[123]/(imu_px4|mocap|uwb_range|uwb_passive)\.csv|timeshift\.yaml)',key):continue
            assert q.file_size<24*(1<<20) and q.compress_size<7*(1<<20)
            p=HERE/(key+'.gz')
            p.parent.mkdir(parents=True,exist_ok=True)
            if p.exists():
                val=gzip.decompress(p.read_bytes())
            else:
                start=q.header_offset
                s.prefetch=start,s.block(start,min(s.n,start+q.compress_size+len(key.encode())+512))
                val=z.read(q)
                p.write_bytes(gzip.compress(val,mtime=0,compresslevel=5))
            import zlib
            assert len(val)==q.file_size and zlib.crc32(val)==q.CRC
            d[key]=dict(bytes=len(val),crc32=f'{q.CRC:08x}',sha256=hashlib.sha256(val).hexdigest())
            print(key,len(val),flush=True)
    assert len(d)==13,len(d)
    inventory={'doi':CAT['doi'],'url':row['download_url'],'archive':row['name'],'size':s.n,'members':d}
    target=HERE/(row['name']+'.selection.json')
    if target.exists():assert json.loads(target.read_text())==inventory
    else:target.write_text(json.dumps(inventory,indent=2)+'\n')
    print('Read',s.loaded,'bytes with HTTP ranges',flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:
        obtain(next(d for d in CAT['files'] if d['name']==name+'.zip'))
