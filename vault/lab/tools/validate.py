"""Cross-artifact checks. Fail before sealing for any unresolved source, missing output or bad fixture."""
from pathlib import Path
import re,subprocess as sp,json,xml.etree.ElementTree as ET
import nbformat,numpy as np,pandas as pd
from PIL import Image,ImageStat
from settings import BOOKS,STUDIOS,VIEWS,RELEASE
from common import RUN,ROOT,REPO,COMMIT,get,dump,sha,folder
def table(name):return pd.read_csv(RUN/(name+'.csv'))
def obj(name):return get(RUN/(name+'.json'))
def validate():
    assert not (RUN/'manifest.json').exists(),'Run python run.py verify for a sealed archive'
    REPO=ROOT/'.runtime/original'
    report=dict(id=RUN.name,provenance='Synthetic experiments, third-party measurements, analytical checks and application sessions. No new hardware measurements.',commit=COMMIT)
    report['tracked_files']=len(obj('reference/checkout_sha256'))
    for k,v in obj('reference/checkout_sha256').items():assert v==sha(REPO/k),k
    assert not sp.check_output(['git','--no-optional-locks','-C',REPO,'status','--porcelain'])
    assert sp.check_output(['git','--no-optional-locks','-C',REPO,'rev-parse','HEAD'],text=True).strip()==COMMIT
    reference=obj('reference/comparison')
    assert len(reference['numerics'])==15
    p=reference['publication']
    for lang in ['EN','RU','ZH']:
        assert {p[k][lang]['pages'] for k in p}=={56}
        assert len({p[k][lang]['text'] for k in p})==1
    # The published commit and the rebuild used different Rust builds in the archived experiment.
    assert p['fresh']['wasm_sha256']==sha(RUN/'reference/engine.wasm')
    archive=get(ROOT/'results/reference/comparison.json')['publication']
    assert p['commit']['wasm_sha256']==archive['commit']['wasm_sha256']
    report['engine']={k:v['wasm_sha256'] for k,v in p.items()}
    report['same_as_original_rebuild']=p['fresh']['wasm_sha256']==archive['fresh']['wasm_sha256']
    report['max_reference_delta']=max(f['vs_commit']['max_delta'] for f in reference['numerics'].values())
    assert report['max_reference_delta']<1e-6
    assert '15 passed' in (RUN/'reference/rebuild.log').read_text()
    dims={}
    for name,total in {'browser/installed-blackout':6001,'timing/blackout':6001,'timing/subsets':16,'timing/paired':165,
                        'geometry/bounds':30,'timing/unseen_onsets':1536,'sync/against_source':12,'chain/against_source':8,
                        'extensions/summary':52,'extensions/trials':3328,'transfer/summary':12,'field/observations-SYNTHETIC':2520,
                        'field/source-parity':32,'field/planned-matrix':2268,'mujoco/cradle':10001,'mujoco/rail':6001,'mujoco/pivot':6001,
                        'abi/grip-direct':130,'sweeps/frames':2700,'output/receiver':420,'surface/residuals':6001,
                        'diversity/pose-trials':640,'diversity/scalar-trials':16,'stylus/captures':480,'stylus/recoveries':10,
                        'radio-data/links':233,'radio-data/epochs':95915,'clusters/draws':5888,'clusters/holdout-draws':4800,
                        'tdoa/flights':39,'tdoa/static':97,'pnp/results':72,'pnp/leverage-summary':24,
                        'channel/erasures':27837,'channel/returns':320,'vive/pairs':995,'vive/return-trials':110,
                        'ambiguity/paths':2001,'ambiguity/window':105,'axis/roll':32445,'block/coast-trials':576,'block/trials':1536,
                        'mixture/draws':15360,'opaque/controls':140,'opaque/policy':18,'passive/records':7,
                        'passive/paper-track':556,'passive/poses-empty':16497,'passive/poses-nw':20977,
                        'wifi/transfer':12,'wifi/records':44,'wifi/trials':2240,'wifi/c3-clips':8944,'wifi/confirmed':5760,
                        'wifi/return-cue':140,'wifi/keypoint-control':4}.items():
        u=table(name);dims[name]=list(u.shape)
        assert len(u)==total,(name,len(u),total)
    report['dimensions']=dims
    site=table('browser/installed-blackout')
    pinned=table('browser/commit-blackout')
    assert site.columns.equals(pinned.columns) and site.shape==pinned.shape
    np.testing.assert_allclose(site,pinned,rtol=0,atol=1e-8)
    report['browser_vs_pinned_abs_max']=np.nanmax(abs(site.to_numpy()-pinned.to_numpy()))
    rep=table('timing/blackout')
    assert site.columns.equals(rep.columns) and site.size==216036
    np.testing.assert_allclose(site,rep,rtol=0,atol=1e-8)
    report['browser_abs_max']=np.nanmax(abs(site.to_numpy()-rep.to_numpy()))
    parity=pd.concat([table(x+'/against_source').assign(family=x) for x in ('sync','chain')])
    report['median_peak_abs_max_mm']=max(abs(parity.upstream_mm-parity.independent_mm))
    assert report['median_peak_abs_max_mm']<1.e-7
    report['mcap_messages']=sum(x['events'] for x in obj('mcap/audit'))
    assert report['mcap_messages']==1811
    for file in obj('mcap/audit'):assert file['sha256']==sha(RUN/'mcap'/file['file'])
    assert max(obj('calibration/crosscheck')['abs_max'])<1.e-8
    assert obj('abi/summary')['masks']==4096
    assert obj('sweeps/calibration')['one_equals_two']
    assert max(obj('output/display-check')['pad_worst_px'].values())<1.e-9
    assert obj('surface/audit')['blocked']==905
    assert (RUN/'output/poses.oscstream').stat().st_size==420*92
    names=VIEWS
    report['release']=RELEASE
    report['comparisons']={}
    pub=ROOT/'published'/'docs'
    for key in ['new-chapters','measurements']:
        checks=obj('comparison/'+key)
        for file,digest in checks['inputs'].items():assert sha(pub/file)==digest,file
        report['comparisons'][key]=dict(series=len(checks['results']),values=0)
        for name,row in checks['results'].items():
            assert row['max_delta']<=row['limit'],(key,name)
            report['comparisons'][key]['values']+=int(row.get('count',row.get('n')))
    assert table('wifi/records').frames.sum()==737281
    late=table('wifi/confirmed').query("mode=='biased' and rule=='fresh80' and case=='slow'")
    assert len(late)==32 and late.later_wrong.sum()==43 and (late.later_wrong>0).sum()==16
    assert re.search(r'\d+ passed',(RUN/'logs/tests.log').read_text())
    for key in names:
        f=RUN/'rerun'/key
        assert f.with_suffix('.rrd').stat().st_size>10000
        assert 'verified without error' in f.with_suffix('.verify.txt').read_text()
    report['native_rrds']=len(names)
    books={}
    for path in sorted((RUN/'notebooks').glob('*.ipynb')):
        book=nbformat.read(path,as_version=4);nbformat.validate(book)
        code=[c for c in book.cells if c.cell_type=='code']
        assert [c.execution_count for c in code]==list(range(1,len(code)+1)),path
        assert all(o.output_type!='error' for c in code for o in c.outputs)
        for c in book.cells:
            if c.cell_type=='markdown':
                assert '\\n\\n' not in c.source,path
                for link in re.findall(r'\]\(([^ )]+\.ipynb)\)',c.source):
                    assert (path.parent/link).is_file(),link
        books[path.stem]=len(code)
    assert sorted(k[:2] for k in books)==[f'{i:02}' for i in range(38)]
    report['executed_cells']=sum(books.values());report['notebooks']=books
    report['screens']={}
    for x in (['browser/simulator-'+key for key in ['dark','light']]):
        with Image.open(RUN/(x+'.png')) as im:
            d=ImageStat.Stat(im.convert('L')).stddev[0]
            assert im.width>=1200 and im.height>=800 and d>10,(x,im.size,d)
            report['screens'][x]=[im.width,im.height,round(d,2)]
    figs=[]
    for path in sorted((RUN/'figures').glob('*.svg')):
        ET.parse(path)
        assert 'prefers-color-scheme:dark' in path.read_text()
        with Image.open(path.with_suffix('.png')) as im:im.verify()
        figs.append(path.stem)
    assert len(figs)>=56
    report['figures']=figs
    dump(RUN/'validation.json',report)
    print('Verified source, publication, field fixture, dimensions and cross-tool checks',flush=True)
    print('Layouts',len(figs),'screens',len(report['screens']),'books',len(books),'cells',sum(books.values()))
    print('Peak median parity mm',report['median_peak_abs_max_mm'],'browser absolute discrepancy',report['browser_abs_max'])
if __name__=='__main__':validate()
