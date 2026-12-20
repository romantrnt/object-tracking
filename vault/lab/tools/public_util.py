"""Obtain public research data from the authors' release. Download only required encoded blocks.
7-Zip checks header and selected member CRC. Preserve extracted data with provenance locally.
"""
import csv,hashlib,json,subprocess as sp,os,sys,tempfile,zlib,re,shutil
from pathlib import Path
import requests
if not __debug__:raise SystemExit('Use an interpreter with assertions enabled.')
RD=Path(__file__).resolve().parents[1]
LIB=RD/'library'
CAT=LIB/'catalog'
META=json.loads((CAT/'util-release.json').read_text())
assert META['tag_name']=='dataset-v1.0' and len(META['assets'])==1
asset=META['assets'][0]
assert asset['name']=='dataset.7z' and asset['size']==1861803968
URL=asset['browser_download_url']
assert URL=='https://github.com/learnsyslab/util-uwb-dataset/releases/download/dataset-v1.0/dataset.7z'
SIZE=asset['size']
def get_span(f,start,stop):
    assert 0<=start<stop<=SIZE
    for a in range(start,stop,16*2**20):
        b=min(a+16*2**20,stop)
        with requests.get(URL,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},timeout=(20,100),stream=True) as r:
            if r.status_code!=206:raise ValueError('Unexpected range response',r.status_code)
            assert r.headers['Content-Range']==f'bytes {a}-{b-1}/{SIZE}'
            data=r.content
            assert len(data)==b-a
            f.seek(a);f.write(data);f.flush()
            print('Read bytes',a,b,flush=True)

def inspect(f):
    f.truncate(SIZE)
    get_span(f,0,32)
    get_span(f,SIZE-2**19,SIZE)
    meta=sp.check_output(['7z','l','-slt',f.name],text=True,timeout=30)
    header,members=meta.split('----------\n',1)
    print(header[-270:])
    table=[dict(line.split(' = ',1) for line in g.splitlines() if ' = ' in line) for g in members.strip().split('\n\n')]
    table=[item for item in table if item.get('CRC')]
    assert all('..' not in Path(i['Path']).parts and not os.path.isabs(i['Path']) for i in table)
    print('Files',len(table),'blocks',len({i['Block'] for i in table}))
    catalog=[{k:t.get(k,'') for k in ('Path','Size','Packed Size','CRC','Block','Method')} for t in table]
    (CAT/'util-members.json').write_text(json.dumps(catalog,indent=1)+'\n')
    return catalog

def selected(f,tab):
    import gzip,collections
    dest=LIB/'datasets'/'UTIL-v1'
    dest.mkdir(exist_ok=True)
    out=CAT/'util-data.json'
    summary=json.loads(out.read_text()) if out.exists() else dict(source=URL,release='dataset-v1.0',
        citation='Zhao, Goudar, Qiao and Schoellig, UTIL, IJRR (2024)',
        access='Original public dataset provided for research. No general redistribution permission inferred.',
        selection='All identification CSV and text files, all constellation 4 flight CSV files and their survey.',items={})
    pieces=collections.defaultdict(list)
    blocks={}
    start=32
    for item in tab:
        k=item['Block']
        path=item['Path']
        if item['Packed Size']:
            end=start+int(item['Packed Size'])
            blocks[k]=(start,end)
            start=end
        if not (('/identification-dataset/' in path and path.endswith(('.csv','.txt'))) or
                ('/csv-data/const4/' in path and path.endswith('.csv')) or
                '/survey-results/' in path and 'const4' in path and path.endswith(('.npz','.txt'))):continue
        assert int(item['Size'])<100_000_000
        assert re.fullmatch(r'[a-zA-Z0-9_. +-]+',Path(path).name)
        pieces[k].append(item)
    assert start==SIZE-6437+32
    print('Blocks',list(pieces),'transfer',sum(blocks[k][1]-blocks[k][0] for k in pieces),'bytes.',flush=True)
    assert shutil.disk_usage(dest).free>5*2**30
    def location(item):
        return dest/(Path(item['Path']).name+'.gz')
    assert len(set(location(i) for v in pieces.values() for i in v))==sum(map(len,pieces.values()))
    def verify(item,data):
        assert len(data)==int(item['Size']) and f'{zlib.crc32(data):08X}'==item['CRC']
        return hashlib.sha256(data).hexdigest()
    for k,items in sorted(pieces.items(),key=lambda pair:0 if pair[0]=='105' else int(pair[0])):
        need=[]
        for item in items:
            file=location(item)
            if file.exists():
                assert verify(item,gzip.decompress(file.read_bytes()))==summary['items'][file.name]['raw_sha256']
            else:need.append(item)
        if not need:continue
        get_span(f,*blocks[k])
        # 7-Zip streams selected content to stdout. No file paths, links or programs are extracted.
        blob=sp.check_output(['7z','x','-so','-bd',f.name,*[i['Path'] for i in need]],timeout=120)
        assert len(blob)==sum(int(i['Size']) for i in need)
        j=0
        for item in need:
            h=j+int(item['Size'])
            val=blob[j:h]
            sha=verify(item,val)
            file=location(item)
            assert sha==summary['items'][file.name]['raw_sha256']
            tmp=file.with_suffix('.part')
            tmp.write_bytes(gzip.compress(val,compresslevel=4,mtime=0))
            assert verify(item,gzip.decompress(tmp.read_bytes()))==sha
            tmp.replace(file)
            summary['items'][file.name]=dict(**item,raw_sha256=sha)
            j=h
        out.write_text(json.dumps(summary,indent=1)+'\n')
        print('Verified',k,len(need),len(summary['items']),'files',flush=True)
    print('Complete',len(summary['items']),'items')
if __name__=='__main__':
    with tempfile.NamedTemporaryFile(suffix='.7z',dir=RD/'.runtime') as f:
        tab=inspect(f)
        if '--data' in sys.argv:selected(f,tab)
