"""Import the public CC BY 4.0 measurement fixture archive. All file identities come from the v2 catalog."""
from pathlib import Path
import hashlib,json,zipfile,tempfile,subprocess,sys,os,argparse
here=Path(__file__).resolve().parent
base=here.parents[1]
data=base/'library/datasets/Tooltip'
meta=json.loads((here/'v2.json').read_text())
url='https://data.mendeley.com/public-api/zip/jxww2xj2dr/download/2'
doi='https://doi.org/10.17632/jxww2xj2dr.2'
def sha(s): return hashlib.sha256(s).hexdigest()
def safe(name):
    f=(data/name)
    if any(p in ('..','.') for p in Path(name).parts) or f.is_symlink() or not f.resolve().is_relative_to(data.resolve()):
        raise ValueError(name)
    return f
def check():
    if len(meta)!=126 or len(set(meta.values()))!=126:raise ValueError("catalog")
    for k,v in meta.items():
        if sha(safe(k).read_bytes())!=v: raise ValueError(k)
    return sha((here/'v2.json').read_bytes())
def unpack(file):
    byhash={v:k for k,v in meta.items()};found={}
    with zipfile.ZipFile(file) as f:
        if len(f.infolist())>200 or sum(x.file_size for x in f.infolist())!=50161276:
            raise ValueError("Expected version 2 of "+doi)
        for i in f.infolist():
            if i.is_dir():continue
            b=f.read(i)
            k=byhash[sha(b)]
            if k in found or Path(k).name!=Path(i.filename).name: raise ValueError(k)
            found[k]=b
    if set(found)!=set(meta): raise ValueError("incomplete")
    for k,b in found.items():
        t=safe(k)
        t.parent.mkdir(parents=True,exist_ok=True)
        if t.exists():
            if t.read_bytes()!=b:raise FileExistsError(t)
        else:
            with t.open('xb') as f:f.write(b)
    return check()
def fetch(archive=None):
    if all(safe(k).is_file() for k in meta): return check()
    if archive:return unpack(archive)
    with tempfile.TemporaryDirectory() as folder:
        dst=Path(folder)/'dataset.zip'
        subprocess.run(['curl','-fsSL','--max-filesize','51000000','--max-time','180','--proto','=https','--proto-redir','=https','-o',str(dst),url],check=True)
        if not zipfile.is_zipfile(dst):
            raise ValueError("Archive unavailable. Open "+doi+", select Download All, wait for preparation, then supply --zip FILE.")
        return unpack(dst)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--zip',help='Archive obtained from the official v2 landing page')
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    print(doi, len(meta), 'catalog digest',check() if args.verify else fetch(args.zip))
