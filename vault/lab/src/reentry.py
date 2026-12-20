"""What is counted when a phase track returns? Physical CIR examples plus artificial erasures.
Hold the original peak choices fixed. A gap can change a full decoder. No CDF here is a hardware accuracy.
Cao & Dhekne, 10.5281/zenodo.11496545 CC BY 4.0. See channel.py.
"""
from shape import *
from importlib.util import spec_from_file_location,module_from_spec

LAMBDA=299792458/3.993e9
MM=LAMBDA*1e3/(2*np.pi)
POLICIES=('released','short','project','slope5')
def wrap(x):return (x+np.pi)%(2*np.pi)-np.pi

def readings(raw):
    z=raw['peak_phasediffs'].astype(float)
    ok=np.vectorize(lambda p:bool(np.all(p)))(raw['peak_indices'])
    assert z.shape==ok.shape and ok[0].all() and len(ok)>5
    return np.where(ok,z,np.nan)

def read_solver():
    # Exact utility from the hash-locked zip. No dependency installation.
    with tempfile.TemporaryDirectory(dir=ROOT/'.runtime',prefix='solver-') as wd:
        script=Path(wd)/'MathUtils.py'
        script.write_bytes(original('utils/MathUtils.py'))
        spec=spec_from_file_location('cir_reference',script)
        module=module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.MathUtils()

def solve(solver,raw,p):
    out=[raw['start_position'].copy()]
    for a in p[1:]:
        q=out[-1]
        out.append(solver.localization_solver_multiboards(raw['antenna_positions'],out[0],-a,[(v-.2,v+.2) for v in q],q))
    return np.stack(out)

def roll(z,policy):
    """Track cumulative phase and retain the last actual observation separately for every board."""
    assert policy in POLICIES
    u=np.zeros(z.shape)
    last=np.zeros(z.shape[1],int);j=np.arange(len(last))
    transitions=[]
    for t in range(1,len(u)):
        ok=np.isfinite(z[t])
        # A local extrapolator supplies display coordinates until the first new phase.
        pred=u[t-1]*2-u[t-2] if t>=2 else u[t-1].copy()
        step=wrap(z[t]-z[last,j])
        if policy=='released':
            proposal=u[t-1]+step
        else:
            proposal=u[last,j]+step
            if policy in ('project','slope5'):
                prior=pred.copy()
                if policy=='slope5':
                    # Fit the slope of the last five unbroken, already available phases.
                    h=u[np.maximum(0,last[:,None]-np.arange(4,-1,-1)),j[:,None]]
                    available=(last>=4)&np.all(np.isfinite(z[np.maximum(0,last[:,None]-np.arange(4,-1,-1)),j[:,None]]),axis=1)
                    slope=h@np.arange(-2.,3.)/10
                    prior=np.where(available,u[last,j]+slope*(t-last),prior)
                # No extra winding on a normal step. Keep the non-gap decoder fixed.
                proposal=proposal+np.where(last==t-1,0.,2*np.pi*np.rint((prior-proposal)/(2*np.pi)))
        u[t]=np.where(ok,proposal,pred)
        for k in j[ok&(last<t-1)]:
            b=last[k]
            transitions.append(dict(packet=t+1,board=k+1,missed=t-b-1,
                predicted_excess_mm=(u[t-1,k]-u[b,k])*MM,observed_change_mm=step[k]*MM,
                residual_mm=wrap(u[t,k]-u[b,k]-step[k])*MM,return_change_mm=(u[t,k]-u[b,k])*MM,
                winding=int(round((u[t,k]-u[b,k]-step[k])/(2*np.pi)))))
        last[ok]=t
    return u,transitions

def gaps(i,z,m):
    """Hide L consecutive slots on every receiver. Earlier increments are available to all policies.
    Restrict the contiguous window from the 5th earlier observation up through the first return.
    The full path is used to score changes in the same measurement channel, never to predict."""
    tables=[]
    for L in [1,2,3,4,6,8,12]:
        k=np.arange(4,len(m)-L-1)
        clean=np.logical_and.reduce([np.isfinite(z[k+j]).all(1) for j in range(-4,L+2)])
        k=k[clean]
        v=m[k]-m[k-1]
        # Centre the fit on k-2. Unit spacing in packet number.
        slope=sum(j*m[k-2+j] for j in range(-2,3))/10
        h=m[k+L+1]-m[k]
        short=wrap(z[k+L+1]-z[k])
        assert np.max(abs(wrap(short-h)))<1e-9
        pred=dict(released=L*v+short,short=short,
            project=short+2*np.pi*np.rint(((L+1)*v-short)/(2*np.pi)),
            slope5=short+2*np.pi*np.rint(((L+1)*slope-short)/(2*np.pi)))
        idx=pd.DataFrame(dict(test=i,missed=L,last_packet=k+1,return_packet=k+L+2))
        for name,q in pred.items():idx[name]=np.max(abs(q-h)*MM,axis=1)
        tables.append(idx)
    return pd.concat(tables)

def run():
    out=folder('channel')
    solver=read_solver()
    episodes=[];results=[];traces=[];erased=[]
    for i in [1,2,3]:
        a=record(i)
        raw=a['raw'];z=readings(raw);m=raw['accum_phasediff']
        erased.append(gaps(i,z,m))
        t=a['t']
        frozen=register(a,.40)
        test=score_part(t,frozen['train_count'])
        print('test',i,'slots',len(z),'missing',np.isnan(z).sum(),flush=True)
        for key in POLICIES:
            u,events=roll(z,key)
            e=pd.DataFrame(events)
            episodes.append(e.assign(test=i,policy=key))
            phase=np.abs(wrap(u-z+z[0]))*MM
            if key=='released':np.testing.assert_allclose(u,m,atol=1.e-10,rtol=0)
            else:assert np.nanmax(phase)<1.e-7
            path=solve(solver,raw,u)
            if key=='released':np.testing.assert_allclose(path,raw['est_positions'],atol=1.e-9,rtol=0)
            q=dict(a,x=path[a['packet']-1])
            own=register(q,.40)
            data=dict(test=i,policy=key,packet=q['packet'],elapsed_s=t,held_out=test)
            data.update({k+'_m':q['x'][:,j] for j,k in enumerate('xyz')})
            for mode,fit in [('shared',frozen),('refit',own)]:
                est,y=paired(q,fit);error=norm(est-y)
                data[mode+'_mm']=1000*error
                results.append(dict(test=i,policy=key,alignment=mode,**summary(error[test]),offset_ms=1000*fit['offset_s'],
                     fit_mm=fit['fit_rms_mm'],closure95_mm=np.nanpercentile(phase,95),closure_max_mm=np.nanmax(phase),
                     returned=len(e),abs_above01=int((e.residual_mm.abs()>.1).sum()),nonzero_wraps=int((e.winding!=0).sum())))
            traces.append(pd.DataFrame(data))
            print(key,'self-consistency max (mm)',np.nanmax(phase),'later P90 (mm)',results[-1]['p90_mm'],flush=True)
    full=pd.concat(erased)
    rows=[]
    for (i,L),tab in full.groupby(['test','missed']):
        for name in POLICIES:
            x=tab[name]
            rows.append(dict(test=i,missed=L,policy=name,blocks=len(x),p95_mm=np.percentile(x,95),p99_mm=np.percentile(x,99),
                 peak_mm=x.max(),over_half=int(sum(x>LAMBDA*500)),above01=int(sum(x>.1))))
    for title,table in [('returns',pd.concat(episodes)),('phase-scores',pd.DataFrame(results)),('phase-frames',pd.concat(traces)),
                        ('erasures',full),('erasures-by-record',pd.DataFrame(rows))]:
        table.to_csv(out/(title+'.csv'),index=False,float_format='%.12g')
    dump(out/'gap-config.json',dict(wavelength_m=LAMBDA,hz=3.993e9,seed=None,policies=POLICIES,
         peak_selection='Fixed to the full CIR replay. Undetected peak pairs count as unavailable.',
         hidden='All boards, clean five-packet history through return. All overlapping windows.',
         measure='Largest absolute inter-antenna path-change discrepancy against complete processing at return. mm.',
         clocks='Packet-index slope. Optical pairing follows dataset.json.',
         source='Cao & Dhekne, data 10.5281/zenodo.11496545, CC BY 4.0. Derived controls and analysis.'))
if __name__=='__main__':run()
