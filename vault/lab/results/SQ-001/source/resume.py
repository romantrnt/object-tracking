"""Complete only unrecorded time-order controls in a validated partial sequence study."""
from models import *
def finish(name,log):
    assert re.fullmatch('SQ-[a-zA-Z0-9-]+',name) and __debug__
    dst=root/'runs'/name
    assert dst.is_dir() and not (dst/'manifest.json').exists()
    X,table,short,meta=data()
    config=json.loads((dst/'setup.json').read_text())
    assert config['inputs']==meta and config['seed']==seed
    assert config['aeon']==aeon.__version__ and config['numpy']==np.__version__ and config['sklearn']==sklearn.__version__
    assert digest(dst/'source/models.py')==digest(tree/'models.py')
    grid=list(splits(table));design=[(n,m,s,f,a,b) for n,m in [(741,'tree'),(100,'tree'),(741,'rocket'),(100,'rocket'),(741,'scrambled')]
                                    for s,f,a,b in grid if m!='scrambled' or s=='joint']
    assert len(design)==180
    recorded=[r.split() for r in log.read_text().splitlines() if re.match('^[0-9]+ ',r) and r.endswith(' s')]
    nobs=len(recorded)
    assert 148<=nobs<180
    file=dst/'decisions.csv';before=digest(file);data0=file.read_bytes()
    r=pd.read_csv(file)
    assert len(r)==sum(len(b) for *_,b in design[:nobs])
    assert not r.duplicated(['model','packets','split','case']).any()
    y=table.code.to_numpy()
    ref0=pd.read_csv(ref/'c3-sensitivity.csv').query("condition=='fixed'").set_index('case').pred
    times=[];i0=0
    for j,(n,m,s,f,a,b) in enumerate(design[:nobs]):
        z=recorded[j]
        assert z[:7]==list(map(str,[j+1,m,n,s,f,len(a),len(b)]))
        v=r.iloc[i0:i0+len(b)]
        assert (v.model==m).all() and (v.packets==n).all() and (v.fold==f).all() and (v.split==s).all()
        assert np.array_equal(v[keys].to_numpy(),table.loc[b,keys].to_numpy())
        assert np.array_equal(v.pred==v.code,v.correct) and np.array_equal(v.permuted_labels==v.code,v.null_correct)
        mismatch=None
        if (m,n,s)==('tree',741,'joint'):
            mismatch=int((ref0.loc[v.case].to_numpy()!=v.pred.to_numpy()).sum())
            assert mismatch==0
        times.append(dict(scope=s,fold=f,packets=n,method=m,seconds=float(z[7]),train=len(a),test=len(b),
                     tree_replay_different=mismatch,source='log rounded total'))
        i0+=len(b)
    assert i0==len(r)
    print('Prefix verified',nobs,len(r),before,flush=True)
    save(dst/'continuation.json',dict(completed=nobs,start=now(),before_sha256=before,length=len(data0),
        description='Stopped between complete folds. Timing totals for the completed prefix come from the live log to 1 ms. '
        'Readout subtotals and alpha were in memory only and remain blank. All before-prefix labels, fold membership, '
        'case order, correctness and reference agreement verified. No classifier rerun for these predictions.'))
    shutil.copyfile(__file__,dst/'source/resume.py')
    x=normalise(X,True)
    for j,(n,m,s,f,a,b) in enumerate(design[nobs:],nobs+1):
        assert (m,n,s)==('scrambled',741,'joint')
        t=time.perf_counter()
        p,control,details=series(x,y,a,b,f)
        v=decision(table,b,p,control,m,s,f,n,details)
        sec=time.perf_counter()-t
        times.append(dict(scope=s,fold=f,packets=n,method=m,seconds=sec,train=len(a),test=len(b),source='run',**details))
        v.to_csv(file,mode='a',header=False,index=False)
        print(j,m,n,s,f,len(a),len(b),round(sec,3),'s',flush=True)
    assert file.read_bytes()[:len(data0)]==data0
    res=pd.read_csv(file)
    assert len(res)==9*len(X) and len(times)==180
    assert not res.duplicated(['model','packets','split','case']).any()
    pd.DataFrame(times).to_csv(dst/'cost.csv',index=False)
    summarise(res,dst)
    save(dst/'finished.json',dict(end=now()))
    save(dst/'manifest.json',{str(f.relative_to(dst)):digest(f) for f in sorted(dst.rglob('*')) if f.is_file()})
    print('Sealed',name,digest(dst/'manifest.json'))
if __name__=='__main__':finish(sys.argv[1],Path(sys.argv[2]))
