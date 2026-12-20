"""Fetch only named public measurement sets. Downloads are separate from the repository.
Only fetch requests make network connections. Verify before running external implementations.
"""
from pathlib import Path as P
import sys,os,hashlib,shutil,json,subprocess as sp,argparse,gzip,tempfile
root=P(__file__).resolve().parents[1]
catalog=root/'provenance/catalog'
lib=root/'library'
meta=root/'provenance/downloads.json'
data=json.loads(meta.read_text())
labels={
    'ranges':{'5996710.json':'catalog/5996710.json'},
    'vive':{'vive-data.json':'catalog/vive-data.json'},
    'passive':{'passive.json':'datasets/Passive/record.json'},
    'esp':{'test-group.json':'datasets/CSI/test-group.json'},
    'util':{'util-data.json':'catalog/util-data.json','util-release.json':'catalog/util-release.json'}}
source=json.loads((catalog/'util-data.json').read_text())
if not __debug__:raise SystemExit('Run with assertions enabled.')
def check(p,row):
    if not p.is_file():raise SystemExit(f'Missing {p.relative_to(root)}. See DATA.md.')
    with p.open('rb') as f:
        if p.stat().st_size!=row['bytes'] or hashlib.file_digest(f,'sha256').hexdigest()!=row['sha256']:
            raise SystemExit('File does not match the frozen release. New downloads are discarded. Check the source or existing local file: '+str(p.relative_to(root)))
def get(p,row):
    if p.is_file():
        check(p,row)
        return
    assert p.resolve().is_relative_to(lib.resolve()) and not p.is_symlink()
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=p.parent) as d:
        tmp=P(d)/'download'
        print('Reading',p.relative_to(root),row['bytes'],'bytes',flush=True)
        sp.run(['curl','-q','--proto','=https','--proto-redir','=https','--fail','--silent','--show-error',
            '--location','--retry','3','--retry-all-errors','--connect-timeout','40','--speed-limit','250',
            '--speed-time','100','--max-filesize',str(row['bytes']),'-o',str(tmp),row['url']],check=True)
        check(tmp,row)
        if p.exists():raise FileExistsError(str(p))
        tmp.rename(p)
def prepare(group):
    for name,path in labels.get(group,{}).items():
        p=lib/path
        if not p.exists():
            p.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(catalog/name,p)
        if name=='util-data.json':assert json.loads(p.read_text())==source
        else:assert p.read_bytes()==(catalog/name).read_bytes(),p
def verify(group):
    for name,path in labels.get(group,{}).items():
        assert json.loads((lib/path).read_text())==json.loads((catalog/name).read_text()),name
    for key,row in data.get(group,{}).items():check(root/key,row)
    if group=='util':
        for key,item in source['items'].items():
            p=lib/'datasets/UTIL-v1'/key
            with gzip.open(p,'rb') as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==item['raw_sha256'],key
    print('Verified',group,flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['list','fetch','verify','prepare','schema'])
    p.add_argument('groups',nargs='*')
    args=p.parse_args()
    allgroups=list(data)+['util']
    if args.action=='list':
        for group in data:
            print(f"{group:12} {len(data[group]):4} files   {sum(r['bytes'] for r in data[group].values()):14,} B")
        print('util          236 members of the 1,861,803,968 B release. Downloaded as selected blocks.')
        return
    if args.action=='schema':
        verify('passive')
        folder=lib/'datasets/Passive/schemas'
        target=root/'.runtime/ot-record'
        target.mkdir(exist_ok=True,parents=True)
        proto=sorted(str(f) for f in folder.rglob('*.proto'))
        assert len(proto)==6
        sp.run(['protoc','-I',str(folder),'--python_out='+str(target),*proto],check=True)
        print('Generated the TensorFlow record readers. No TensorFlow runtime is needed.')
        return
    groups=allgroups if args.groups==['all'] else args.groups
    if not groups or not set(groups)<=set(allgroups):p.error('Choose one or more dataset names, or all. Use list for names.')
    for group in groups:
        if args.action in ('fetch','prepare'):
            prepare(group)
            if args.action=='prepare':continue
            if group=='util':
                (lib/'datasets').mkdir(parents=True,exist_ok=True)
                (root/'.runtime').mkdir(exist_ok=True)
                sp.run([sys.executable,str(root/'tools/public_util.py'),'--data'],check=True)
            for key,row in data.get(group,{}).items():get(root/key,row)
        verify(group)
if __name__=='__main__':main()
