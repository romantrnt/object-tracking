"""Independent implementation of a planar passive baseline.
Method references: Euchner et al., arXiv:2504.09924v2, Sections II–IV, Fig. 2, Table I.
Numerical controls: Jeija/ESPARGOS-Passive-ChannelCharting f17642fc, notebooks 1/3/4.
Parameters from those references, independent algebra and implementation. No imported notebook code.
"""
from passrec import *
from scipy.sparse.linalg import LinearOperator, eigsh
from scipy.optimize import minimize
from functools import lru_cache
from time import perf_counter
SEED=12701
OUT=RUN/'passive'
A=np.array([v['location'] for v in SPEC['antennas']])
DX=np.array([v['rightvector'] for v in SPEC['antennas']])
DY=np.array([v['upvector'] for v in SPEC['antennas']])
FWD=unit(np.cross(DX,DY))
assert np.max(np.abs(FWD-np.array([v['normalvector'] for v in SPEC['antennas']])))<.0002
M=4*8*53
SPACE=2*np.pi*.06*SPEC['frequency']/299792458
LO=A[:,:2].min(0)-1
HI=A[:,:2].max(0)+1
def table_for(key):
    f=pd.read_csv(OUT/f'{key}-packets.csv')
    assert f.t.is_unique and (f.used==(f.valid&(f.zero==0)&(f.tx>=0))).all()
    return f.loc[f.used].sort_values('t',kind='stable').reset_index(drop=True)
def usable_blocks(key):
    # Match the packet ledger. Preserve the original time base across rejected packets.
    last=-np.inf
    for t,tx,p,r,h in blocks(key):
        if last==-np.inf:origin=t.min()
        if np.any(np.diff(t)<=0):
            j=np.argsort(t,kind="stable")
            # One packet reordered by 39 ms inside the same one-second robot slot.
            assert key=="robot" and np.all(np.floor(t-origin)==np.floor(t[j]-origin))
            t,tx,p,r,h=t[j],tx[j],p[j],r[j],h[j]
        assert t[0]>last and (np.diff(t)>0).all()
        last=t[-1]
        ok=(tx>=0)&np.isfinite(r).all((1,2,3))&np.isfinite(h).all((1,2,3,4))&(np.abs(h).max(-1)>0).all((1,2,3))
        if not ok.any():continue
        if ok.all():yield t,tx,p,r,h
        else:yield t[ok],tx[ok],p[ok],r[ok],h[ok]
def weighted(r,h):
    # RSSI is a power level in dB. Apply the amplitude ratio.
    # A uniform permutation over 53 tones cancels in the Gram and spatial covariances.
    return (h*np.power(10.,.05*r)[...,None]).reshape(len(h),M)
def data(key):
    f=table_for(key)
    x=np.empty((len(f),M),np.complex64)
    a=0
    for t,tx,p,r,h in usable_blocks(key):
        x[a:a+len(t)]=weighted(r,h)
        assert np.array_equal(tx,f.tx.values[a:a+len(t)])
        a+=len(t)
    assert a==len(f)
    return f,x
def modes(x,k=2):
    """Right singular subspace, Hermitian matvec avoids a 1696-square sample scatter.
    Returned columns form a basis V. A new complex row x is detrended by x - x V V*.
    """
    y=np.ascontiguousarray(x,np.complex64)
    m=y.shape[1]
    def apply(v):
        return (y.T@(y@v).conj()).conj()
    rng=np.random.default_rng(SEED)
    v=rng.standard_normal(m)+1j*rng.standard_normal(m)
    w,u=eigsh(LinearOperator((m,m),matvec=apply,dtype=y.dtype),v0=v.astype(y.dtype),
               k=k,which='LA',tol=1e-6)
    order=np.argsort(-w)
    w,u=w[order],u[:,order]
    v=np.linalg.qr(u)[0]
    residual=norm((apply(v)-v*w).T)/w
    assert np.max(residual)<.0003, residual
    return v,w/np.vdot(y,y).real,residual
def basis(f,x,k=2):
    vc=[];ratios=[];res=[]
    for id in range(4):
        v,p,err=modes(x[f.tx.values==id],k)
        vc.append(v);ratios.append(p);res.append(err)
    return np.array(vc),np.array(ratios),np.array(res)
def detrend(x,v):
    return x-(x@v)@v.conj().T
def covariances(x,tx,V=None):
    """One azimuth covariance per packet and array, summing both rows and all tones."""
    out=np.empty((len(tx),4,4,4),np.complex64)
    for source in range(4):
        idx=tx==source
        h=x[idx]
        if V is not None:h=detrend(h,V[source])
        z=h.reshape(-1,4,2,4,53).transpose(0,1,3,2,4).reshape(-1,4,4,106)
        out[idx]=z@tr(z.conj())
    return out
def per_packet(x,tx,V):
    return np.concatenate([covariances(x[a:a+512],tx[a:a+512],V) for a in range(0,len(tx),512)])
def peaks(R):
    """One incoming plane wave. Forward/backward covariance equals unitary MUSIC here.
    Construct the polynomial through the lags of the orthogonal projector.
    """
    n=R.shape[-1]
    f=(R.astype(np.complex128)+R[...,::-1,::-1].conj())/2
    _,B=np.linalg.eigh(f)
    s=B[...,-1]
    proj=np.eye(n)-s[...,None]*s.conj()[...,None,:]
    coeff=np.stack([np.trace(proj,axis1=-2,axis2=-1,offset=i) for i in range(n-1,-n,-1)],axis=-1)
    roots=[]
    for line in coeff.reshape(-1,2*n-1):
        z=np.roots(line)
        z=z[np.abs(z)<1]
        roots.append(z[np.argmax(np.abs(z))])
    return np.asarray(roots).reshape(R.shape[:-2])
def steering(pos):
    direction=pos[...,None,:]-A
    pair=np.stack([(direction*FWD).sum(-1),(direction*DX).sum(-1)],axis=-1)
    return unit(pair)
@lru_cache(maxsize=8)
def grid(h,n=100):
    X,Y=np.meshgrid(*np.linspace(LO,HI,n).T)
    xy=np.column_stack([X.ravel(),Y.ravel()])
    return xy,steering(np.column_stack([xy,np.full(len(xy),h)])).reshape(-1,8).T
def likelihood(q,z,w):
    p=np.array([*q,z])-A
    b=np.stack([(p*FWD).sum(-1),(p*DX).sum(-1)],axis=-1)
    d=norm(b)[:,None]
    u=b/d
    scalar=(u*w).sum(-1,keepdims=True)
    grad=(w-scalar*u)/d
    return (-scalar.sum(), -(grad[:,:1]*FWD+grad[:,1:]*DX).sum(0)[:2])
def observed(z,spacing=np.pi):
    a=np.arcsin(np.clip(np.angle(z)/spacing,-1,1))
    return np.stack([np.cos(a),np.sin(a)],axis=-1)*(5*np.abs(z)**6)[...,None]
def solve(w,h,exact=False,side=100):
    xy,g=grid(float(h),side)
    best=np.concatenate([np.argmax(w[j:j+192].reshape(-1,8)@g,axis=1) for j in range(0,len(w),192)])
    q=xy[best].copy()
    if exact:
        for i,row in enumerate(w):
            opt=minimize(likelihood,q[i],args=(h,row),method='BFGS',jac=True,options=dict(gtol=1e-8))
            q[i]=opt.x
    return q
def paper_bins(f):
    t=f.t.to_numpy()
    a=0
    while a<len(t):
        b=np.searchsorted(t,t[a]+1.,side='right')
        if np.unique(f.tx.values[a:b]).size==4:yield a,b
        a=b
def reduce_groups(f,S,pairs):
    T=f.tx.to_numpy()
    out=[]
    for a,b in pairs:
        x=T[a:b]
        out.append(sum(S[a:b][x==k].mean(0,dtype=np.complex128) for k in range(4)))
    return np.stack(out)
def summary(v):
    q=np.quantile(v,[.5,.90,.95,.99,1])
    return dict(mean=np.mean(v),rms=np.sqrt(np.mean(v*v)),median=q[0],p90=q[1],p95=q[2],p99=q[3],maximum=q[4],within_20mm=np.sum(v<=.02),n=len(v))
def verify():
    # A single noiseless hypothesized wave plus a weak orthogonal component.
    rng=np.random.default_rng(SEED)
    angles=np.linspace(-1.,1.,107)
    a=np.exp(1j*np.pi*np.outer(np.sin(angles),np.arange(4)))
    noise=rng.standard_normal((len(a),4,5))+1j*rng.standard_normal((len(a),4,5))
    m=a[:,:,None]*a.conj()[:,None,:]+1e-5*noise@tr(noise.conj())
    err=np.max(abs(np.arcsin(np.angle(peaks(m))/np.pi)-angles))
    assert err<.0002
    u=steering(np.array([[.1,3.,-.5],[.8,1.2,-.5],[3.,5.,-.5]]))
    v=solve(u,-.5,True)
    assert np.max(abs(v-np.array([[.1,3.],[.8,1.2],[3.,5.]])))<1e-6
    print('phase sign and triangulation verified. Largest test angle deviation (rad)',err)
def main():
    folder('passive')
    verify()
    start=perf_counter()
    f,x=data('walk')
    v,p,r=basis(f,x)
    print('top two shares',p,'residual',r.max(),flush=True)
    c=per_packet(x,f.tx.values,v)
    del x
    pairs=list(paper_bins(f))
    t=f.t.to_numpy()
    p3=f[['x','y','z']].to_numpy()
    center=np.stack([p3[a:b].mean(0) for a,b in pairs])
    last=p3[[b-1 for a,b in pairs]]
    root=peaks(reduce_groups(f,c,pairs))
    z=float(p3[:,2].mean())
    measurements=observed(root)
    print('groups',len(pairs),'assumed z from reference',z)
    g=pd.DataFrame(dict(first=[a for a,b in pairs],stop=[b for a,b in pairs],
        start_s=[t[a] for a,b in pairs],mean_s=[t[a:b].mean() for a,b in pairs],last_s=[t[b-1] for a,b in pairs],
        x=center[:,0],y=center[:,1],end_x=last[:,0],end_y=last[:,1]))
    rows=[]
    for name,V,height in [('published_model', measurements,z),('fixed_plane',measurements,-.50),
                 ('raised_plane',measurements,-.25),('lowered_plane',measurements,-.75),('metric_spacing',observed(root,SPACE),-.50)]:
        q=solve(V,height,True)
        g[name+'_x']=q[:,0];g[name+'_y']=q[:,1]
        for when,target in [('mean',center),('last',last)]:
            err=norm(q-target[:,:2])
            g[name+'_'+when]=err
            rows.append(dict(variant=name,z=height,reference=when,**summary(err)))
    for j,k in enumerate(['north','west','south','east']):
        g[k+'_phase']=np.angle(root[:,j])
        g[k+'_radius']=np.abs(root[:,j])
    tab=pd.DataFrame(rows)
    tab.to_csv(OUT/'paper-scores.csv',index=False,float_format='%.12g')
    g.to_csv(OUT/'paper-track.csv',index=False,float_format='%.12g')
    dump(OUT/'paper.json',dict(credit=DOI,source='Euchner et al. 2025, Table I, triangulation, human. R95 in m.',
        published=dict(mean=.322,rms=.499,median=.227,p95=.775),records=len(f),groups=len(g),
        terminal_delay_s=g.last_s.mean()-g.mean_s.mean(),explained=p,residual=r,plane=z,
        convention='All-file moving-target clutter and mean reference z for published_model. Fixed heights in alternatives. Same 1-s groups for both targets. Last is last observed packet, not render time.'))
    print(tab.round(5).to_string(index=False),flush=True)
    print('walltime_s',perf_counter()-start)
if __name__=='__main__':main()
