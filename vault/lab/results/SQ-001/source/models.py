"""A fresh transform per split. No access to a live receiver or to future rows in an early prefix."""
from pathlib import Path
import os,sys,shutil,json,hashlib,time,datetime,re,platform
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import aeon,sklearn,numpy as np,pandas as pd
from aeon.transformations.collection.convolution_based import MiniRocket
from sklearn.linear_model import RidgeClassifierCV
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score

tree=Path(__file__).resolve().parent
root=tree.parents[1]
raw=root/'.runtime/sequence'
ref=(root/'results' if (root/'results/wifi').is_dir() else root/'runs/OT-002')/'wifi'
seed=12701
keys='case site person code trial'.split()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def digest(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def save(f,obj):f.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def data():
    meta=json.loads((raw/'ready.json').read_text())
    assert digest(raw/'amplitude.npy')==meta['cache'] and digest(raw/'short.csv')==meta['short']
    assert digest(ref/'c3-fixed.csv')==meta['reference']
    X=np.load(raw/'amplitude.npy',mmap_mode='r',allow_pickle=False)
    frame=pd.read_csv(ref/'c3-fixed.csv')
    short=pd.read_csv(raw/'short.csv')
    assert len(frame)==len(short)==len(X)==2236 and np.array_equal(frame.case,short.case)
    assert X.shape==(2236,52,741) and np.isfinite(X).all()
    return X,frame,short,meta

def splits(data):
    for i in range(4):
        for j in range(8):
            sa=data.site.to_numpy()==i+1
            pa=data.person.to_numpy()==j+1
            a,b=np.flatnonzero(~(sa|pa)),np.flatnonzero(sa&pa)
            assert set(data.site[a]).isdisjoint(data.site[b]) and set(data.person[a]).isdisjoint(data.person[b])
            yield 'joint',10*(i+1)+j+1,a,b
    for i in range(5):
        r=(data.trial.to_numpy()-1)%5==i
        yield 'repetition',i+1,np.flatnonzero(~r),np.flatnonzero(r)

def normalise(z,permuted=False):
    """Per-clip z score over only the chosen prefix. No pooled room or population statistics."""
    x=np.array(z,order='C',dtype=np.float32,copy=True)
    x-=x.mean((1,2),keepdims=True,dtype=np.float64)
    x/=x.std((1,2),keepdims=True,dtype=np.float64)+1e-8
    if permuted:
        gen=np.random.default_rng(4103)
        for q in x:gen.shuffle(q,axis=1)
    assert np.isfinite(x).all()
    return x

def series(x,y,a,b,fold,check=False):
    tr=MiniRocket(n_kernels=10000,random_state=seed,n_jobs=1)
    t=time.perf_counter()
    tr.fit(x[a])
    train=tr.transform(x[a])
    test=tr.transform(x[b])
    if check:
        assert np.array_equal(test[:4],tr.transform(x[b[:4]]))
        alt=MiniRocket(n_kernels=10000,random_state=seed,n_jobs=1).fit(x[a])
        assert np.array_equal(alt.transform(x[b[:4]]),test[:4])
    assert train.shape==(len(a),9996) and test.shape==(len(b),9996)
    mid=time.perf_counter()
    estimator=make_pipeline(StandardScaler(with_mean=False),RidgeClassifierCV(alphas=np.logspace(-3,3,10)))
    estimator.fit(train,y[a])
    pred=estimator.predict(test)
    alpha=float(estimator[-1].alpha_)
    # Deliberately wrong training labels. All covariates, partitions and held-out annotations stay unchanged.
    null=np.random.default_rng(84311+fold).permutation(y[a])
    estimator.fit(train,null)
    control=estimator.predict(test)
    end=time.perf_counter()
    return pred,control,dict(fit_and_transform_s=mid-t,readouts_s=end-mid,alpha=alpha)

def decision(g,b,p,ctrl,m,scope,fold,window,params):
    assert np.isin(p,np.arange(1,8)).all() and len(p)==len(b)
    return g.loc[b,keys].assign(split=scope,fold=fold,packets=window,model=m,pred=p,permuted_labels=ctrl,
                            correct=p==g.code.to_numpy()[b],null_correct=ctrl==g.code.to_numpy()[b])

def evaluate(name,probe=False):
    if not re.fullmatch(r'SQ-[a-zA-Z0-9-]{1,32}',name):raise ValueError('Use a fresh SQ- name')
    X,table,short,meta=data()
    grid=list(splits(table))
    for scope in ('joint','repetition'):
        assert np.array_equal(np.sort(np.concatenate([b for s,f,a,b in grid if s==scope])),np.arange(len(table)))
    y=table.code.to_numpy()
    print('Loaded',X.shape,'raw source',meta['raw'],flush=True)
    if probe:
        # Dimension, repeatability and CPU check only. Do not use this subset for reporting scores.
        a=np.r_[0:90,560:650,1150:1240,1690:1780]
        b=np.r_[2150:2220]
        z=normalise(X)
        u=normalise(X[:,:,:100])
        altered=X[:3].copy()
        altered[:,:,100:]=1.e8
        assert np.array_equal(u[:3],normalise(altered[:,:,:100]))
        shuffled=normalise(X[:20],True)
        assert not np.array_equal(z[:20],shuffled)
        assert np.array_equal(np.sort(z[:20],2),np.sort(shuffled,2))
        assert np.allclose((z[:3]@np.transpose(z[:3],(0,2,1))),shuffled[:3]@np.transpose(shuffled[:3],(0,2,1)),rtol=1e-4,atol=.002)
        p,c,info=series(z,y,a,b,11,True)
        print('Probe',len(p),'complete, seed repeated. Raw sequence and prefix checks pass.',info)
        return
    dst=root/'runs'/name
    dst.mkdir(parents=True,exist_ok=False)
    (dst/'source').mkdir()
    for f in tree.iterdir():
        if f.is_file() and f.name!='record.py':shutil.copyfile(f,dst/'source'/f.name)
    d=dict(id=name,start=now(),seed=seed,row_shuffle=4103,wrong_label_seed='84311+fold',inputs=meta,
        python=platform.python_version(),aeon=aeon.__version__,sklearn=sklearn.__version__,numpy=np.__version__,
        pandas=pd.__version__,activity='numeric codes 1–7',folds={'joint':32,'repetition':5},notes='See plan.md. No new physical observations.')
    save(dst/'setup.json',d)
    reference=pd.read_csv(ref/'c3-sensitivity.csv').query("condition=='fixed'").set_index('case').pred
    rows=[];times=[]
    for n,method in [(741,'tree'),(100,'tree'),(741,'rocket'),(100,'rocket'),(741,'scrambled')]:
        if method=='tree':
            z=(table if n==741 else short)[[f'd{i}' for i in range(80)]].to_numpy()
        else:z=normalise(X[:,:,:n],method=='scrambled')
        for s,f,a,b in grid:
            if method=='scrambled' and s!='joint':continue
            start=time.perf_counter()
            if method=='tree':
                model=ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,max_features='sqrt',
                         random_state=seed,class_weight='balanced',n_jobs=1)
                p=model.fit(z[a],y[a]).predict(z[b])
                ctrl=model.fit(z[a],np.random.default_rng(84311+f).permutation(y[a])).predict(z[b])
                if n==741 and s=='joint':
                    mismatch=int((p!=reference.loc[table.loc[b,'case']].to_numpy()).sum())
                else:mismatch=None
                details=dict(tree_replay_different=mismatch)
            else:p,ctrl,details=series(z,y,a,b,f)
            r=decision(table,b,p,ctrl,method,s,f,n,details)
            duration=time.perf_counter()-start
            times.append(dict(scope=s,fold=f,packets=n,method=method,seconds=duration,train=len(a),test=len(b),**details))
            rows.append(r)
            r.to_csv(dst/'decisions.csv',mode='a',header=len(rows)==1,index=False)
            print(len(rows),method,n,s,f,len(a),len(b),round(duration,3),'s',flush=True)
        del z
    results=pd.concat(rows,ignore_index=True)
    assert len(rows)==180 and len(results)==9*len(X)
    assert not results.duplicated(['model','packets','split','case']).any()
    pd.DataFrame(times).to_csv(dst/'cost.csv',index=False)
    summarise(results,dst)
    save(dst/'finished.json',{'end':now()})
    save(dst/'manifest.json',{str(f.relative_to(dst)):digest(f) for f in sorted(dst.rglob('*')) if f.is_file()})
    print('Sealed',name,digest(dst/'manifest.json'))
def summarise(r,dst):
    pairs=[];summary=[];cells=[]
    rng=np.random.default_rng(12701)
    sites=rng.integers(0,4,size=(10000,4));people=rng.integers(0,8,size=(10000,8))
    def stats(series):
        z=series.to_numpy().reshape(4,8)
        score=z[sites[:,:,None],people[:,None,:]].mean((1,2))
        lo,hi=np.quantile(score,[.025,.975])
        return dict(equal_cell=z.mean(),low=lo,high=hi,min_cell=z.min(),max_cell=z.max())
    for (s,n),frame in r.groupby(['split','packets']):
        cellscores={}
        for model,g in frame.groupby('model'):
            cell=g.groupby(['site','person']).correct.mean()
            assert len(cell)==32 and len(g)==2236
            cellscores[model]=cell
            cells.append(cell.rename('accuracy').reset_index().assign(model=model,packets=n,split=s))
            summary.append(dict(split=s,packets=n,model=model,n=len(g),correct=int(g.correct.sum()),
             micro=g.correct.mean(),macro=balanced_accuracy_score(g.code,g.pred),null=g.null_correct.mean(),**stats(cell)))
        for left,right in [('rocket','tree'),('rocket','scrambled')]:
            if right not in cellscores:continue
            q=frame.pivot(index='case',columns='model',values='correct')
            diff=cellscores[left]-cellscores[right]
            pairs.append(dict(split=s,packets=n,left=left,right=right,win=int((q[left]&~q[right]).sum()),
                 loss=int((q[right]&~q[left]).sum()),ahead=int((diff>0).sum()),**stats(diff)))
    for file,res in [('scores',pd.DataFrame(summary)),('pairs',pd.DataFrame(pairs)),('cells',pd.concat(cells))]:
        res.to_csv(dst/(file+'.csv'),index=False,float_format='%.12g')
        if file!='cells':print(res.round(4).to_string(index=False))
if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions are required')
    evaluate(sys.argv[1],probe='--probe' in sys.argv)
