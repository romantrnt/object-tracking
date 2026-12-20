"""Constrain compatible returns with the Euclidean minimum enclosing ball in R^3.
Read a MATLAB recording in GNU Octave to cross-check the F11c index.
"""
from itertools import combinations
import tempfile,subprocess as sp,zipfile
import numpy as np,pandas as pd
from scipy.spatial.distance import cdist
from vive import ZIP,max_group
from common import RUN,folder,dump,norm
def balls(x):
    # A smallest enclosing ball has <=4 active supports. Solve in their affine hull.
    # The same argument applied to any maximum inlier set proves optimality of its count.
    centers=[x];support=[[i+1] for i in range(len(x))]
    for n in (2,3,4):
        idx=np.array(list(combinations(range(len(x)),n)))
        if not idx.size:continue
        w=x[idx]
        u=w[:,1:]-w[:,0:1]
        mask=np.linalg.matrix_rank(u)==n-1
        b=u[mask]
        # Min-norm displacement c solving b c = |b|^2/2, hence c is in the span of b.
        v=(np.linalg.pinv(b,rcond=1.e-14)@((b*b).sum(2)*.5)[...,None])[...,0]
        centers.append(w[mask,0]+v)
        support.extend((idx[mask]+1).tolist())
    C=np.vstack(centers)
    D=cdist(C,x)
    rad=np.sort(D,axis=1)
    result=[]
    for n,i in enumerate(rad.argmin(0),1):
        r=rad[i,n-1]
        inside=np.nonzero(D[i]<=r+1e-6)[0]
        assert len(inside)>=n
        result.append(dict(n=n,r_mm=r,support=' '.join(map(str,support[i])),includes=' '.join(map(str,inside+1)),
            cx_mm=C[i,0],cy_mm=C[i,1],cz_mm=C[i,2]))
    return pd.DataFrame(result)

def check_octave(dest):
    with tempfile.TemporaryDirectory(dir=dest) as td,zipfile.ZipFile(ZIP) as z:
        from pathlib import Path
        files=[k for k in z.namelist() if '/figure 11c/cover_' in k and k.endswith('.mat')]
        assert len(files)==1
        (Path(td)/'trial.mat').write_bytes(z.read(files[0]))
        code='s=load("-hdf5","trial.mat");assert(isequal(size(s.data),[20 180 6]));m=squeeze(mean(s.data,2));a=m-mean(m);dlmwrite("mean.csv",a,"precision","%.17g");'
        sp.run(['octave-cli','--quiet','--no-init-file','--no-history','--eval',code],check=True,cwd=td,timeout=25)
        a=np.loadtxt(Path(td)/'mean.csv',delimiter=',')
    t=pd.read_csv(dest/'return-trials.csv').query('fig == "11c"')
    b=t[['x_mm','y_mm','z_mm','yaw_deg','pitch_deg','roll_deg']].values
    a[:,:3]*=1000
    np.testing.assert_allclose(a,b,rtol=0,atol=1e-9)
    paper=np.array([153,-57,6.2,18.6,-3.9])
    vals=a[:,1:]*[.1,.1,1,1,1]
    hit=np.nonzero((abs(paper-vals)<[.5,.5,.05,.05,.05]).all(1))[0]+1
    assert list(hit)==[19]
    dump(dest/'caption-check.json',dict(figure='11c',page=16,printed_trial=18,
        dimensions='Y cm Z cm yaw pitch roll degrees',printed=paper,observed_at_18=vals[17],
        matched_trials=hit,observed_at_19=vals[18],max_array_difference=float(abs(a-b).max()),
        conclusion='The five printed components for trial 18 match row 19 in v1.0.0. Preserve both and keep all trial labels in file order.'))
    print('GNU Octave agrees',abs(a-b).max(),'mm or deg. Fig 11c printed 18 matches',hit,vals[18])
def run():
    dest=folder('vive')
    check_octave(dest)
    table=pd.read_csv(dest/'return-trials.csv')
    allsets={k:g[['x_mm','y_mm','z_mm']].values for k,g in table.groupby('fig',sort=False)}
    y=pd.read_csv(RUN/'stylus'/'recoveries.csv')[['X_m','Y_m','Z_m']].values*1000
    allsets['fixed-tip']=y-y.mean(0)
    frames=[]
    for k,x in allsets.items():
        r=balls(x)
        L=cdist(x,x)
        assert r.r_mm.iloc[-1]+1e-6>=L.max()/2
        assert np.diff(r.r_mm).min()>-1e-6
        top=r[r.r_mm<=20].n.max()
        clique=max_group(L,40)
        assert top<=clique
        print(k,'compatible',top,'pair upper',clique,'radius',r.r_mm.iloc[-1],'r(leave one)',r.r_mm.iloc[-2],'r(next)',r.r_mm.iloc[top] if top<len(r) else '-')
        frames.append(r.assign(fig=k))
    pd.concat(frames).to_csv(dest/'radius.csv',index=False)
    times=[]
    with zipfile.ZipFile(ZIP) as f:
        from vive import mat
        rows=mat(f.read(next(k for k in f.namelist() if k.endswith('20170111105759_20trials.mat'))))
        for i,row in enumerate(rows,1):
            t=[v.timeStamp for v in row]
            changes=np.count_nonzero(np.diff([v.vive[0] for v in row]))
            times.append(dict(trial=i,frames=len(row),first=t[0],last=t[-1],unique_times=len(set(t)),changes_in_x=changes))
    assert all(c['unique_times']==1 and c['changes_in_x']>0 for c in times)
    pd.DataFrame(times).to_csv(dest/'timing.csv',index=False)
if __name__=='__main__':run()
