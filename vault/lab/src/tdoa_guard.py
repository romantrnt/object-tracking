"""Check the largest miss and a separate volume test on public flights.
This pass retains every candidate, even if an operational policy would withhold it.
"""
from tdoa_refine import *
def inspect(g,a,idx,baseline,ref,dest):
    s=g['valid'][idx]
    i=g['i'][idx,s];j=g['j'][idx,s]
    dt=g['dt'][idx,s];y=g['y'][idx,s]
    ai=a[i];aj=a[j]
    def residual(x):
        pos=x[:3]+dt[:,None]*x[3:]
        r=(norm(pos-aj)-norm(pos-ai)-y)/SCALE
        return np.r_[np.sign(r)*np.sqrt(np.log1p(r**2)),x[3:]/VSIG]
    starts=[('reported',baseline),('centre',np.r_[START,0,0,0])]
    starts.extend((f'station {q}',np.r_[.8*p+.2*START,0,0,0]) for q,p in enumerate(a))
    fits=[]
    for title,z in starts:
        b=least_squares(residual,z,jac='3-point',ftol=1.e-12,xtol=1.e-12,gtol=1.e-12,max_nfev=240)
        fits.append(dict(start=title,cost=b.cost,x=b.x[0],y=b.x[1],z=b.x[2],v_mps=norm(b.x[3:]),
            error_mm=norm(b.x[:3]-ref)*1000,success=b.success))
    m=pd.DataFrame(fits)
    m.to_csv(dest/'extreme-solutions.csv',index=False)
    pd.DataFrame(dict(i=i,j=j,t_offset_s=dt,measurement_m=y,
        prediction_m=signed(a,i,j,baseline[:3]+dt[:,None]*baseline[3:]))).to_csv(dest/'extreme-events.csv',index=False)
    print(m.round(4).to_string(index=False),flush=True)
def run():
    dest=folder('tdoa')
    a=anchors();lo=a.min(0)-.5;hi=a.max(0)+.5
    r=pd.read_csv(dest/'refined.csv.gz')
    tab=r[r.method=='cauchy'].reset_index(drop=True)
    worst=tab.loc[tab.error_mm.idxmax()]
    position=[];checks=[]
    for p in sorted((dest/'series').glob('const4*.npz')):
        d=np.load(p)
        g=pack(d['t'],d['i'],d['j'],d['obs_m'])
        s,valid=interpolate(d['reference_s'],d['antenna_m'],g['end'])
        m=tab[tab.key==p.stem].copy()
        # Recompute the state to add position/velocity and geometry to the earlier scalar diagnostics.
        x,status,_,_,_=converge(g,a,True)
        np.testing.assert_equal(status,m.status.to_numpy())
        e=1000*norm(x[:,:3]-s)
        np.testing.assert_allclose(e[m.error_mm.notna()],m.error_mm.dropna(),atol=1e-6,rtol=1.e-10)
        if p.stem==worst.key:
            k=np.argmin(abs(g['end']-worst.t))
            inspect(g,a,k,x[k],s[k],dest)
        for j,c in enumerate('xyz'):
            m[c]=x[:,j];m['v'+c]=x[:,j+3];m['ref_'+c]=np.where(valid,s[:,j],np.nan)
        m['inside']=((x[:,:3]>=lo)&(x[:,:3]<=hi)).all(1)
        m['ref_inside']=valid&((s>=lo)&(s<=hi)).all(1)
        m['eligible']=m.issued&m.inside
        position.append(m)
        print(p.stem,'outside',sum(m.issued&~m.inside),flush=True)
    data=pd.concat(position)
    data.to_csv(dest/'tag-paths.csv.gz',index=False,float_format='%.10g',compression={'method':'gzip','mtime':0})
    for label,block in [('all',data),*list(data.groupby('trial'))]:
        z=block[block.eligible]
        checks.append(dict(trial=label,n=len(block),issued=block.issued.sum(),ref=block.ref.sum(),
            excluded_reference_outside=(block.ref&~block.ref_inside).sum(),outside=(block.issued&~block.inside).sum(),
            retained=len(z),paired=z.ref.sum(),peak_mm=z.error_mm.max(),p95_mm=z.error_mm.quantile(.95),
            above100=(z.error_mm>100).sum(),within20=(z.error_mm<=20).sum()))
    final=pd.DataFrame(checks)
    final.to_csv(dest/'room-guard.csv',index=False)
    print(final.round(3).to_string(index=False))
    dump(dest/'guard-design.json',dict(low_m=lo,high_m=hi,rule='Axis-aligned bounds of eight surveyed anchors padded 0.5 m on every side.',
        extreme=worst.key,seconds=worst.t,posthoc='The guard and multi-start checks were prompted by the largest refined miss. No generalization claim.'))
if __name__=='__main__':run()
