"""Matched-count triangulation. Only synthetic angular and prior-position noise."""
from pathlib import Path
import itertools, json
import numpy as np
from survey import CORNERS, CENTER

nodes = np.array(CORNERS+[CENTER])
I = np.eye(3)
S = 32
P = np.array(list(itertools.product(np.arange(.625,10,1.25),np.arange(.625,10,1.25),[.65,1.5,2.5])))
def unit(v):
    return v / np.linalg.norm(v,axis=-1,keepdims=True)
def perp(u):
    return I-u[...,None]*u[...,None,:]

def select4(prior):
    # Optimize from a noisy prior only, with no access to the current rays.
    v=prior[:,None,:]-nodes
    F=perp(unit(v))/np.sum(v*v,axis=-1)[...,None,None]
    best=np.full(len(prior),np.inf)
    selected=np.zeros((len(prior),9),bool)
    for ids in itertools.combinations(range(9),4):
        J=F[:,ids].sum(axis=1)
        cost=np.trace(np.linalg.inv(J),axis1=-2,axis2=-1)
        take=cost<best
        selected[take]=np.isin(np.arange(9),ids)
        best[take]=cost[take]
    assert np.all(selected.sum(axis=1)==4)
    return selected

def solve(rays,weights,origins):
    a=perp(rays)*weights[...,None,None]
    b=(a@origins[...,None]).sum(axis=1)
    return np.linalg.solve(a.sum(axis=1),b)[...,0]

def experiment():
    rng=np.random.default_rng(11623)
    truth=np.tile(P,(S,1))
    prior=truth+rng.normal(0,.05,truth.shape)
    subset=select4(prior)
    v=unit(truth[:,None,:]-nodes)
    noise=rng.normal(size=v.shape)
    rays=unit(v+.001*(perp(v)@noise[...,None])[...,0])
    weights=1/np.sum((prior[:,None,:]-nodes)**2,axis=-1)
    moved=nodes.copy()
    moved[8,0]+=.03
    results={}
    for name,mask,origins in [('top',np.arange(9)<4,nodes),('pick',subset,nodes),
            ('all',True,nodes),('n9',True,moved),('common',True,nodes+np.array([.03,0.,0.]))]:
        fit=solve(rays,mask*weights,origins)
        if name=='all':baseline=fit
        if name=='common':np.testing.assert_allclose(fit-baseline,np.tile([.03,0.,0.],(len(fit),1)),atol=1e-10)
        err=(fit-truth)*1000
        e=np.linalg.norm(err,axis=1).reshape(S,len(P))
        results[name]=dict(median=np.median(e),p95=np.percentile(e,95),peak=e.max(),
            bias=err.mean(axis=0).tolist(),rms=np.sqrt(np.mean(e**2)),over=int((e>20).sum()),
            trial_p95=np.percentile(e,95,axis=1).tolist(),
            spatial=np.median(e,axis=0).reshape(8,8,3).round(3).tolist())
    base=np.array(results['top']['trial_p95'])
    change=np.array(results['pick']['trial_p95'])-base
    draws=rng.integers(0,S,(20000,S))
    return dict(seeds=S,positions=len(P),rows=results,median_delta=np.median(change),
            wins=int((change<0).sum()),ci95=np.percentile(np.median(change[draws],axis=1),[2.5,97.5]).tolist())

if __name__=='__main__':
    data=experiment()
    Path(__file__).with_suffix('.json').write_text(json.dumps(data,allow_nan=False,separators=(',',':'))+'\n')
    print({k:v for k,v in data.items() if k!='rows'})
    for k,row in data['rows'].items():
        print(k,{j:v for j,v in row.items() if j not in ['spatial','trial_p95']})
