"""Blind to user names and locations. Numeric trial codes for the public ESP-Fi HAR release.
Wen et al., Ad Hoc Networks, 10.1016/j.adhoc.2026.104192, CC BY 4.0 data.
Only the precomputed 950 x 52 CSI amplitudes are used. Never run archive code.
"""
from wifi import *
from scipy.io import loadmat
import subprocess as sp,itertools

NBYTES=395392
URL='https://github.com/AutoSmartGroup/ESP-Fi-HAR/tree/c8bf6aa0d680fa02695c85a82b05e79b3ebb10c4'
BY_README='run fall walk turn jump squat arm_wave'.split()
def git_blob(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def records():
    if sha(ESP)!=EHASH:raise ValueError('Data fingerprint mismatch')
    paths=sp.check_output(['unrar','lb','-p-',str(ESP)],text=True).splitlines()
    members=[k for k in paths if k.endswith('.mat')]
    assert len(members)==2240==len(set(members))
    assert all('/mat/' in f and 'EnvironmentNo.' in f for f in members)
    # The pinned archive uses fixed-length uncompressed MATLAB records. Check against direct extraction.
    with sp.Popen(['unrar','p','-p-','-inul',str(ESP),'*.mat'],stdout=sp.PIPE) as p:
        try:
            for i,name in enumerate(members):
                b=p.stdout.read(NBYTES)
                if len(b)!=NBYTES or not b.startswith(b'MATLAB 5.0 MAT-file'):raise ValueError((i,name,len(b)))
                if i%233==0 or i in [559,560,1119,1120,1679,1680,2239]:
                    assert b==sp.check_output(['unrar','p','-p-','-inul',str(ESP),name])
                k=Path(name).stem
                room,person,code,trial=map(int,k.split('-'))
                assert name.startswith(f'EnvironmentNo.{room}')
                a=loadmat(io.BytesIO(b))['CSIamp']
                assert a.shape==(950,52) and np.isfinite(a).all() and (a>=0).all()
                yield room,person,code,trial,k,a,git_blob(b)
            if p.stdout.read(1):raise ValueError('Unconsumed data')
            assert p.wait()==0
        finally:
            if p.poll() is None:p.terminate()

def features(a):
    """Raw level is a nuisance baseline. Dynamics use spectral shape and temporal differences."""
    g=np.sqrt(np.mean(a*a,axis=1))
    x=a/np.maximum(g[:,None],1.e-9)
    static=dict(level=g.mean(),**{f'a{k}':v for k,v in enumerate(x.mean(axis=0))})
    l=lambda u: np.log(np.maximum(u,1.e-7))
    def dyn(q):
        e=np.sqrt(np.mean(q*q,axis=1))
        return [*np.quantile(e,[.1,.25,.5,.75,.90,.97]),np.mean(e),np.std(e),
                *np.quantile(q.std(0),[.1,.5,.9])]
    y=x-np.median(x,axis=0)
    f=dyn(y)+dyn(l(g)[:,None]-np.median(l(g)))
    for lag in (1,4,16,64):
        f+=dyn(x[lag:]-x[:-lag])
    # Frequencies here are cycles per clip. No assumption about sampling rate.
    spec=np.abs(np.fft.rfft((x-x.mean(0))*np.hanning(len(x))[:,None],axis=0))**2
    spectrum=spec[1:].sum(1)
    energy=spectrum/max(spectrum.sum(),1.e-9)
    cuts=[0,2,4,8,16,32,64,128,256,len(energy)]
    f+=[energy[i:j].sum() for i,j in zip(cuts,cuts[1:])]
    eig=np.linalg.eigvalsh(y.T@y)[::-1]
    f+=list(eig[:5]/max(1.e-9,eig.sum()))
    return {**static,**{f'd{k}':v for k,v in enumerate(f)}}

def load():
    out=folder('wifi')
    published=get(LIB/'test-group.json')
    test={Path(r['path']).stem:r for r in published['records']}
    assert len(test)==560
    manifest=[];summary=[]
    for room,person,code,trial,k,a,bid in records():
        match=k in test
        if match:assert room==3 and test[k]['sha']==bid and test[k]['size']==NBYTES
        item=dict(case=k,site=room,person=person,code=code,trial=trial)
        manifest.append(dict(**item,reference=match,blob=bid,digest=hashlib.sha256(a.astype('<f8').tobytes()).hexdigest(),
            label=test[k]['path'].split('/')[-2] if match else None,readme=BY_README[code-1],
            empty_packets=np.sum(np.sum(a,axis=1)==0),zeros=np.sum(a==0)))
        summary.append(dict(**item,**features(a)))
        if len(manifest)%560==0:print(len(manifest),'clips',flush=True)
    d=pd.DataFrame(manifest)
    assert set(d.case)=={'-'.join(map(str,c)) for c in itertools.product(range(1,5),range(1,9),range(1,8),range(1,11))}
    pairs=d[d.reference].groupby(['code','readme','label']).size().rename('matching_blobs').reset_index()
    assert pairs.matching_blobs.eq(80).all() and len(pairs)==7
    print(pairs.to_string(index=False))
    print('duplicated arrays',d.digest.duplicated().sum(),'all-zero packets',d.empty_packets.sum(),'zeros',d.zeros.sum())
    d.to_csv(out/'trials.csv',index=False)
    pairs.to_csv(out/'codebook.csv',index=False)
    pd.DataFrame(summary).to_csv(out/'trial-features.csv',index=False,float_format='%.12g')
    dump(out/'matrix.json',dict(source=URL,sha256=EHASH,licence='CC BY 4.0',layout=[950,52],seed=None,
         derived='Clip level and packet-normalised fluctuation features. Use the numeric class code. Site 3 folders conflict with README.'))
if __name__=='__main__':load()
