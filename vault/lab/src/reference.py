"""Rebuild a Git archive in a private temporary directory. Only this adapter runs upstream code."""
import csv,os,subprocess as sp,shutil,tempfile,re,base64,hashlib
from common import *
REPO=BUILT

def compare(a,b):
    """Match structure and values. Compare CSV text as text unless both values are numbers."""
    def scan(left,right):
        if isinstance(left,dict):
            assert set(left)==set(right)
            for k in left:yield from scan(left[k],right[k])
        elif isinstance(left,(tuple,list)):
            assert len(left)==len(right)
            for v,w in zip(left,right):yield from scan(v,w)
        else:
            if left==right:return
            try:yield abs(float(left)-float(right))
            except (TypeError,ValueError):raise AssertionError((left,right))
    def data(path):
        if path.suffix=='.json':return get(path)
        return list(csv.reader(path.read_text().splitlines()))
    if sha(a)==sha(b):return dict(byte_equal=True,max_delta=0)
    errors=list(scan(data(a),data(b)))
    return dict(byte_equal=False,changed_values=len(errors),max_delta=max(errors,default=0))

def build():
    out=folder('reference')
    def git(*args):return sp.check_output(['git','--no-optional-locks','-C',REPO,*args])
    assert git('rev-parse','HEAD').decode().strip()==COMMIT
    assert not git('status','--porcelain'), 'The source tree has local edits. Verify before using local comparisons.'
    files=git('ls-files','-z').decode().strip('\0').split('\0')
    digests={name:sha(REPO/name) for name in files}
    dump(out/'checkout_sha256.json',digests)
    env=os.environ.copy()
    env['PATH']=os.getenv('OT_BASELINE_BIN',str(ROOT/'.repro/bin'))+os.pathsep+env['PATH']
    env.pop('PYTHONPATH',None)
    with tempfile.TemporaryDirectory(dir=out,prefix='archive-') as tmp:
        tmp=Path(tmp)
        sp.run(['tar','-xf','-','-C',tmp],input=git('archive','--format=tar',COMMIT),check=True)
        assert all(sha(tmp/n)==v for n,v in digests.items())
        with (out/'rebuild.log').open('w') as log:
            sp.run(['sh','docs/reproduce.sh'],cwd=tmp,env=env,stdout=log,stderr=sp.STDOUT,check=True)
        result={}
        for name in ('chain.csv','chain.json','events.json','inertial.json','layouts.json','optical-trials.json','paired.csv','peaks.csv','radio.csv','rates.json','rays.json','restart.csv','subsets.csv','survey.json','trials.json'):
            f=tmp/'docs'/name
            result[name]={'vs_commit':compare(REPO/'docs'/name,f)}
            shutil.copyfile(f,out/name)
        wasm=tmp/'target/wasm32-unknown-unknown/release/object_tracking.wasm'
        shutil.copyfile(wasm,out/'engine.wasm')
        shutil.copyfile(tmp/'dist/index.html',out/'rebuilt.html')
        packs={}
        for label,path in [('commit',REPO),('fresh',tmp)]:
            d=path/'dist'
            html=(d/'index.html').read_text()
            segment=re.search(r"atob\('([a-zA-Z0-9+/=]+)'\)",html).group(1)
            buf=base64.b64decode(segment)
            check={'wasm_sha256':hashlib.sha256(buf).hexdigest(),'index_sha256':sha(d/'index.html')}
            for lang in ['EN','RU','ZH']:
                file=d/f'Object-Tracking-{lang}.pdf'
                pdf=sp.check_output(['pdftotext','-layout',file,'-'])
                check[lang]={'pdf':sha(file),'text':hashlib.sha256(pdf).hexdigest(),'pages':pdf.count(b'\x0c')}
            packs[label]=check
        assert packs['fresh']['wasm_sha256']==sha(wasm)
        dump(out/'comparison.json',dict(numerics=result,publication=packs))
        print('Numeric differences',[(k,v['vs_commit']['max_delta']) for k,v in result.items() if not v['vs_commit']['byte_equal']])
        print('PDF text matches',[(k,packs['fresh'][k]['text']==packs['commit'][k]['text']) for k in ['EN','RU','ZH']])
        print('Fresh engine matches pinned',packs['fresh']['wasm_sha256']==packs['commit']['wasm_sha256'])
        assert all(v[arm]['max_delta']<1e-6 for v in result.values() for arm in v)
    assert not git('status','--porcelain')
if __name__=='__main__':build()
