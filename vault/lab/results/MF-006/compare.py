"""Compare frozen refinements with the geometric controls, on the complete requested timeline."""
from measure import *
from tempfile import TemporaryDirectory
def seek(k):
    p=ROOT/'runs'/k
    if not p.is_dir():p=ROOT/'results'/k
    assert p.is_dir(),p
    return p
def collect(out,keys):
    manifest={};elapsed=[];base={};last=None
    methods={'MP':'photometry','ME':'edge'}
    for k in keys:
        p=seek(k)
        for name,h in get(p/'manifest.json').items():assert sha(p/name)==h
        manifest[k]=sha(p/'manifest.json')
        j=get(p/'setup.json')
        if last is not None:assert j['input_manifest']==last
        last=j['input_manifest']
        spec=j['layout']
        group=methods[k.split('-')[0]]
        assert group not in base
        raw=pd.read_csv(p/'corners.csv')
        base[group]=raw[raw.solved].copy()
        elapsed.append(dict(variant=group,attempts=len(raw),solved=int(raw.solved.sum()),p50_ms=raw.ms.median(),p95_ms=raw.ms.quantile(.95)))
    stem=spec['regime']
    source=seek(spec['source'])
    for k,h in spec['inputs'].items():assert sha(source/k)==h
    setup=get(source/'setup.json')
    setup['shots']=spec['ticks']
    def read(label):
        f=pd.read_csv(source/(stem+'-'+label+'.csv'))
        return f[f.tick.isin(setup['shots'])].copy()
    raw=read('detected')
    base[spec['method']]=raw[raw.method==spec['method']].copy()
    frames=read('frames')
    frames=frames[frames.method==spec['method']].copy()
    bundle=[];observations=[]
    for method,d in base.items():
        j=frames.copy();j['method']=method
        counts=d.groupby(['camera','tick']).size().to_dict()
        j['count']=[counts.get(pair,0) for pair in zip(j.camera,j.tick)]
        bundle.append(j)
        d['method']=method
        # Retain all requested times even when a quality condition rejects every candidate.
        if not d.empty:observations.append(d[['camera','tick','code','method',*corners]])
    params=dict(scale=spec['scale'],side_mm=spec['side_mm'],shutter_ms=spec['shutter_ms'],family=spec['family'])
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory(dir=out) as td:
        tmp=Path(td)
        pd.concat(bundle).to_csv(tmp/(stem+'-frames.csv'),index=False)
        pd.concat(observations).to_csv(tmp/(stem+'-detected.csv'),index=False)
        read('reference').to_csv(tmp/(stem+'-reference.csv'),index=False)
        allrows,usage=evaluate(setup,tmp,stem,params)
    summary=scores(allrows)
    print(summary.query("rule=='all' and solver=='stereo'")[['method','device_id','n','pose','xyz20','tip20','wall50','joint','corner_px_p50','axis_deg_p50','wall_mm_p50','wall_mm_p95']].round(3).to_string(index=False),flush=True)
    allrows.to_csv(out/'poses.csv.gz',index=False,compression=dict(method='gzip',mtime=0),float_format='%.12g')
    summary.to_csv(out/'scores.csv',index=False,float_format='%.12g')
    pd.DataFrame(elapsed).to_csv(out/'service.csv',index=False,float_format='%.12g')
    dump(out/'setup.json',dict(refinements=manifest,window_input=last,layout=spec,
         scoring='Fixed coded detections with independent refinement stages. The raw baseline uses the same native detections with no extra fit. Missing corners yield no pose.'))
    for k in [Path(__file__),Path(__file__).with_name('measure.py')]:shutil.copyfile(k,out/k.name)
    dump(out/'manifest.json',{f.name:sha(f) for f in out.iterdir() if f.is_file()})
    print('Sealed',out.name,sha(out/'manifest.json'),len(allrows),'requests',len(summary),'summary rows')
if __name__=='__main__':
    a,*keys=sys.argv[1:]
    assert keys and re.fullmatch('MF-[A-Za-z0-9-]+',a) and all(re.fullmatch('M[PE]-[A-Za-z0-9-]+',k) for k in keys)
    collect(ROOT/'runs'/a,keys)
