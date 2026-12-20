"""Make a private cache of unpadded amplitudes. Run from the lab folder with the ordinary scientific stack."""
from pathlib import Path
import os,sys,json,hashlib,time
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
from esp import records,features,EHASH
import pandas as pd,numpy as np
old=root/'results' if (root/'results/wifi').is_dir() else root/'runs/OT-002'
ref=old/'wifi'
storage=root/'.runtime/sequence'
storage.mkdir(parents=True,exist_ok=True)
x=pd.read_csv(ref/'c3-fixed.csv')
idkeys='case site person code trial'.split()
a=pd.read_csv(ref/'c3-audit.csv')
assert x.case.is_unique and len(x)==2236
idx=x.merge(a[idkeys+['unique','excluded']],on=idkeys,how='left',validate='one_to_one')
assert not idx.excluded.any() and idx.unique.min()==741 and idx['case'].equals(x['case'])
t=pd.read_csv(ref/'trials.csv')
assert set(t[~t.digest.duplicated(keep=False)].case)==set(x.case)
seen=set()
lookup=dict(zip(x.case,x.index))
def digest(f):
    with f.open('rb') as b:return hashlib.file_digest(b,'sha256').hexdigest()
def run():
    start=time.monotonic()
    mat=storage/'amplitude.npy'
    if mat.exists():
        assert (storage/'ready.json').is_file() and digest(mat)==json.loads((storage/'ready.json').read_text())['cache']
        print('Existing verified cache',digest(mat))
        return
    path=storage/'partial.npy'
    a=np.lib.format.open_memmap(path,mode='w+',dtype='<f4',shape=(len(x),52,741))
    raw=t.set_index('case').digest.to_dict()
    short=[]
    for site,person,code,trial,case,array,blob in records():
        assert raw[case]==hashlib.sha256(array.astype('<f8').tobytes()).hexdigest()
        if case not in lookup:continue
        assert case not in seen
        seen.add(case)
        i=lookup[case]
        assert (site,person,code,trial)==tuple(x.loc[i,idkeys[1:]])
        a[i]=array[:741].T
        short.append(dict(case=case,**features(array[:100])))
        if i%227==0:
            long=features(array[:741])
            np.testing.assert_allclose(x.loc[i,list(long)].to_numpy(dtype=float),list(long.values()),atol=1e-10,rtol=1e-8)
        if len(seen)%500==0:print('verified',len(seen),round(time.monotonic()-start,1),flush=True)
    assert seen==set(lookup)
    a.flush()
    del a
    pd.DataFrame(short).set_index('case').loc[x.case].to_csv(storage/'short.csv',float_format='%.12g')
    path.rename(mat)
    meta=dict(raw=EHASH,reference=digest(ref/'c3-fixed.csv'),cache=digest(mat),short=digest(storage/'short.csv'),
       shape=[len(x),52,741],type='float32',source='ESP-Fi HAR, Wen et al., 10.1016/j.adhoc.2026.104192, CC BY 4.0')
    (storage/'ready.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta)
if __name__=='__main__':run()
