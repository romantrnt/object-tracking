"""Cross-record localization with a causal receive window. XY reference is used only for scoring.
Calibrate on a separate walk or a reserved empty prefix. No test normalization.
"""
from passive import *
from itertools import combinations
PANE=-.5
def steering_vector(points):
    # Direction cosine across adjacent columns, for the measured pitch, frequency and 3D baselines.
    d=unit(points[...,None,:]-A)
    phase=SPACE*np.sum(d*DX,axis=-1)
    return np.exp(1j*phase[...,None]*np.arange(1,4)).reshape(*points.shape[:-1],12)
def front(r):
    # A normalized Bartlett score per array, 1/4 constant removed. No dynamic reweighting.
    trr=np.trace(r,axis1=-2,axis2=-1).real
    assert (trr>0).all()
    return .5*np.stack([np.trace(r,axis1=-2,axis2=-1,offset=d) for d in (1,2,3)],axis=-1)/trr[...,None]
def plane(xy,height=PANE):
    return np.concatenate([xy,np.full(xy.shape[:-1]+(1,),height)],axis=-1)
@lru_cache(maxsize=2)
def spectrum_grid(height=PANE):
    x,y=np.meshgrid(*[np.arange(a,b+.001,.12) for a,b in zip(LO,HI)])
    xy=np.column_stack([x.ravel(),y.ravel()])
    return xy,steering_vector(plane(xy,height))
def beam(B,mask=None,height=PANE):
    h=B.copy()
    if mask is not None:h[:,~mask]=0
    h=h.reshape(len(B),-1)
    x,F=spectrum_grid(height)
    # Re(A B) for many candidate locations, avoid storing a complex score cube.
    G=np.c_[F.real,-F.imag].T.copy()
    m=np.c_[h.real,h.imag]
    best=np.concatenate([np.argmax(m[a:a+192]@G,axis=1) for a in range(0,len(h),192)])
    q=x[best]
    for dr in [.04,.01]:
        step=(np.indices((9,9)).reshape(2,-1).T-4)*dr
        p=np.clip(q[:,None,:]+step[None,:,:],LO,HI)
        for a in range(0,len(h),192):
            s=slice(a,a+192)
            opt=np.real((steering_vector(plane(p[s],height))*h[s,None,:]).sum(-1)).argmax(1)
            q[s]=p[s][np.arange(len(opt)),opt]
    return q
def bins(f,width):
    t=f.t.values
    cells=int(t[-1]//width)
    ends=width*np.arange(1,cells+1)
    from_,stop=np.searchsorted(t,ends-width),np.searchsorted(t,ends)
    n=stop-from_
    tx=f.tx.to_numpy()
    number=np.column_stack([np.diff(np.r_[0,(tx==i).cumsum()[stop-1]]) for i in range(4)])
    assert np.array_equal(number.sum(1),n)
    ok=(number>0).all(1)
    k=np.flatnonzero(ok)
    pairs=list(zip(from_[k],stop[k]))
    def avg(arr):
        c=np.r_[0,np.cumsum(arr)]
        return (c[stop]-c[from_])/np.maximum(n,1)
    # Scoring only. Linear interpolation uses the first measured prism position at or beyond the boundary.
    q=f[['x','y']].to_numpy()
    g=pd.DataFrame(dict(width=width,slot=np.arange(cells),end=ends,usable=ok,count=n,
        n_tx=(number>0).sum(1),mean_s=avg(t),last_s=t[stop-1],x_mean=avg(q[:,0]),y_mean=avg(q[:,1]),
        x=np.interp(ends,t,q[:,0]),y=np.interp(ends,t,q[:,1])))
    g.loc[g['count']==0,['mean_s','last_s','x_mean','y_mean']]=np.nan
    g['age_ms']=(g.end-g.mean_s)*1000
    g['last_gap_ms']=1000*(g.end-g.last_s)
    return g,pairs
def cross_basis(key):
    if key=='nw':
        d,x=data(key)
    elif key=='empty':
        c=[];t0=None
        for t,tx,_,r,h in usable_blocks('empty'):
            if t0 is None:t0=t[0]
            s=t-t0
            ok=(s>=30)&(s<90)
            if ok.any():c.append((tx[ok],weighted(r[ok],h[ok])))
            if s[-1]>=90:break
        d=pd.DataFrame(dict(tx=np.concatenate([q[0] for q in c])))
        x=np.concatenate([q[1] for q in c])
    else:raise ValueError(key)
    V,p,r=basis(d,x)
    assert np.all(p[:,0]>p[:,1])
    dump(OUT/f'calibration-{key}.json',dict(supervised=False,capture=key,packets=len(d),
        retain='30 <= t < 90 s' if key=='empty' else 'all available',explained=p,residual=r))
    return V
def estimate(key,V,tag,widths,extra=False):
    f,x=data(key) if key!='robot' else (table_for(key),None)
    tx=f.tx.values
    def timeblocks():
        if x is None:
            for t,s,p,r,h in usable_blocks(key):yield s,weighted(r,h)
        else:
            for a in range(0,len(x),512):yield tx[a:a+512],x[a:a+512]
    cov=[];raw=[]
    for s,d in timeblocks():
        cov.append(covariances(d,s,V))
        if extra:raw.append(covariances(d,s))
    del x
    C=np.concatenate(cov)
    if extra:raw=np.concatenate(raw)
    out=[]
    for width in widths:
        g,pairs=bins(f,width)
        z=reduce_groups(f,C,pairs)
        h=front(z)
        algs={'bartlett':beam(h)}
        # The reference implementation uses a continuous angular optimum. Preserve it for 1 s.
        if width==1.:
            root=peaks(z)
            algs['angular']=solve(observed(root),PANE,True)
            if extra:
                algs['unfiltered']=beam(front(reduce_groups(f,raw,pairs)))
                algs['centre']=np.broadcast_to(A[:,:2].mean(0),(len(z),2))
                for ab in combinations(range(4),2):
                    algs['pair'+''.join(str(j) for j in ab)]=beam(h,np.isin(np.arange(4),ab))
        k=g.usable.to_numpy()
        assert len(h)==k.sum()
        for name,val in algs.items():
            groups=g.copy()
            groups['calibration']=tag;groups['key']=key;groups['model']=name
            groups.loc[k,['x_est','y_est']]=val
            groups.loc[k,'error_mean']=norm(val-g.loc[k,['x_mean','y_mean']].values)
            groups.loc[k,'error_end']=norm(val-g.loc[k,['x','y']].values)
            out.append(groups)
    return pd.concat(out,ignore_index=True)
def scores(d):
    rows=[]
    for (tag,key,model,width),g in d.groupby(['calibration','key','model','width']):
        ok=g[g.usable]
        if len(ok)==0:continue
        assert np.isfinite(ok.error_end).all() and g.loc[~g.usable,'error_end'].isna().all()
        rows.append(dict(calibration=tag,key=key,model=model,width=width,total=len(g),available=len(ok),
            withheld_s=width*(len(g)-len(ok)),coverage=len(ok)/len(g),
            p95_mean=ok.error_mean.quantile(.95),med_age_ms=ok.age_ms.median(),p95_age_ms=ok.age_ms.quantile(.95),
            p95_last_ms=ok.last_gap_ms.quantile(.95),**summary(ok.error_end.to_numpy())))
    return pd.DataFrame(rows)
def test():
    # A single noiseless point, exact pitched array steering, centred on the fixed-height plane.
    z=np.array([[.05,3.2],[1.5,1.2],[3.,5.],[.44,5.41],[-1.,3.]])
    F=steering_vector(plane(z)).reshape(len(z),4,3)
    a=np.concatenate([F[:,:,:1]*0+1,F],-1)
    r=a[...,None]*a[...,None,:].conj()
    q=beam(front(r))
    print('noiseless control, max miss',norm(z-q).max(),flush=True)
    assert norm(z-q).max()<.01
def main(tag='nw',keys=None):
    folder('passive')
    test()
    v=cross_basis(tag)
    comparison=[]
    for key in (keys or ['sw','circle','still','walk']):
        assert key!=tag
        d=estimate(key,v,tag,[.125,.25,.5,1.] if key!='robot' else [.25,1.],extra=(tag=='nw' and key=='walk'))
        print(key,len(d),flush=True)
        comparison.append(d)
    g=pd.concat(comparison,ignore_index=True)
    a=scores(g)
    a.to_csv(OUT/f'fixed-{tag}.csv',index=False,float_format='%.12g')
    g.to_csv(OUT/f'poses-{tag}.csv',index=False,float_format='%.12g')
    print(a.query("key=='walk' or width==1")[['key','model','width','available','total','med_age_ms','median','p95_mean','p95','maximum','within_20mm']].round(4).to_string(index=False))
if __name__=='__main__':main(*([sys.argv[1],sys.argv[2:]] if len(sys.argv)>1 else []))
