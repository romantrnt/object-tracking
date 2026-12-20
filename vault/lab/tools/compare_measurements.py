"""Compare the compact publication bundle with the original independent processing."""
from common import *
import pandas as pd

def review():
    docs=ROOT/'published'/'docs'
    local=lambda x:pd.read_csv(RUN/(x+'.csv'))
    pub=lambda x:pd.read_csv(docs/(x+'.csv'))
    checks={}
    def test(key,x,y,tol=0.):
        a,b=(np.asarray(v,dtype=float) for v in [x,y])
        np.testing.assert_allclose(a,b,atol=tol,rtol=0,equal_nan=True,err_msg=key)
        checks[key]={'max_delta':float(np.nanmax(abs(a-b))),'limit':tol,'n':int(np.isfinite(a).sum())}
    def match(a,b,cols,n):
        a,b=(v.set_index(cols.split()) for v in [a,b])
        assert a.index.is_unique and b.index.is_unique
        c=a.index.intersection(b.index)
        assert len(c)==n,(len(c),n)
        return a.loc[c],b.loc[c]
    a=local('channel/correspondence').query("kind=='archive'").reset_index(drop=True)
    b=pub('order')
    test('elapsed s',a.elapsed_s,b.t_s,1e-7)
    test('nearest reference s',a.nearest_time_s,b.near_s,1e-7)
    test('registered path mm',a[['grid_x_m','grid_y_m','grid_z_m']]*1000,b.iloc[:,1:4],1e-6)
    for key,start,name in [('shape_mm',5,'nearest'),('start_forward_mm',8,'paired'),('start_back_mm',8,'reversed')]:
        xyz=b.iloc[:,1:4].to_numpy()
        ref=b.iloc[:,start:start+3].to_numpy()
        if name=='reversed':xyz=xyz[::-1]
        test(name+' mm',a[key],np.linalg.norm(xyz-ref,axis=1),1e-6)
    a,b=match(local('channel/branch-counts').query("test==2").rename(columns={'missed':'hidden','max_speed_m_s':'speed_m_s'}),pub('winding'),'hidden speed_m_s guard_mm',63)
    # Re-running peak identification changes 162 phase entries by more than 0.1 mrad.
    # Treat the archived log as a separate input. Recount its alternatives independently.
    from branches import readings,record,board_times,MM,candidates,wrap,LAMBDA
    t,_=board_times(2)
    raw=record(2,'archive')['raw']
    z=readings(raw)
    test('archive phases',np.c_[t,z],pub('phase'),1e-12)
    m=raw['accum_phasediff']
    n_diff=int(np.nansum(abs(z-readings(record(2)['raw']))>1e-4))
    delta=b.unique-a.unique
    print('Re-extracted phases differing by >0.1 mrad',n_diff,'unique-count deltas by gap',delta[delta!=0])
    assert delta.abs().max()<=1 and abs(delta).sum()==2
    b=pub('winding').set_index(['hidden','speed_m_s','guard_mm'])
    assert len(b)==84 and b.index.is_unique
    audit=[]
    altered=[]
    replay=readings(record(2)['raw'])
    for L,v,guard in b.index:
        i=np.arange(4,len(t)-L-1)
        i=i[np.logical_and.reduce([np.isfinite(z[i+j]).all(1) for j in range(-4,L+2)])]
        j=i+1+L
        # Enumerate all cycles explicitly on the archived measurements. No rounding to a nearest cycle.
        step=wrap(z[j]-z[i])*MM
        bound=(2*v*(t[j]-t[i])*1000+guard)[:,None]
        radius=int(np.ceil((bound.max()+np.max(abs(step)))/(1000*LAMBDA)))
        candidates_mm=step[:,:,None]+LAMBDA*1000*np.arange(-radius,radius+1)
        valid=np.abs(candidates_mm)<=bound[:,:,None]
        chosen=np.take_along_axis(candidates_mm,valid.argmax(2)[:,:,None],axis=2)[:,:,0]
        n=valid.sum(2)
        ok=(n==1).all(1)
        impossible=(n==0).any(1)
        bad=np.max(abs(chosen-(m[j]-m[i])*MM),axis=1)>LAMBDA*500
        if v<.35:
            other=n
        else:
            other,_=candidates(wrap(replay[j]-replay[i])*MM,t[j]-t[i],v,guard)
        for k in np.flatnonzero(ok!=(other==1).all(1)):
            altered.append(dict(last_packet=int(i[k]+1),return_packet=int(j[k]+1),speed_m_s=v,allowance_mm=guard,
                     archive_unique=bool(ok[k]),replay_unique=bool((other[k]==1).all()),
                     bound_mm=float(2*v*(t[j[k]]-t[i[k]])*1000+guard),
                     archive_step_mm=(wrap(z[j[k]]-z[i[k]])*MM).tolist(),
                     replay_step_mm=(wrap(replay[j[k]]-replay[i[k]])*MM).tolist()))
        audit.append([len(i),impossible.sum(),(~(ok|impossible)).sum(),ok.sum(),(bad&ok).sum()])
    test('phase alternatives',audit,b[['windows','impossible','ambiguous','unique','wrong_unique']])
    for file,suffix,n,one,two in [
        ('return-cue','',140,'requested sent valid_bad bad_trials bad_before bad_during bad_after lag_min_ms lag_max_ms centre_wrong tip_wrong forecast_wrong','requested sent any affected_draws before during after first_min_ms first_max_ms centre tip forecast'),
        ('return-draws','-trials',4480,'sent wrong first_ms','sent wrong first_ms')]:
        a,b=match(local('wifi/'+file),pub('reentry'+suffix).rename(columns={'rule':'method'}),'case mode method'+(' draw' if suffix else ''),n)
        test('return'+suffix,a[one.split()],b[two.split()])
    a,b=match(local('wifi/confirmed'),pub('reentry-trials'),'case mode rule draw',5760)
    fields=['sent','wrong','first_ms','confirmed_ms','later_wrong']
    test('time to five',a[fields],b[fields])
    a,b=match(local('wifi/air-calibration'),pub('links-csi'),'train target method condition',48)
    test('transfer counts',a[b.columns[1:]],b.iloc[:,1:])
    test('transfer cut',a.threshold,b.threshold,1e-9)
    for field,col in [('dynamics','change'),('schedule','time_only')]:
        a,b=match(local('wifi/presence-decisions').query("method==@field").rename(columns={'session':'target'}),pub('schedule'),'train target second',850)
        test('session '+field,a[['label','pred']].apply(lambda x:x.map({'empty':0,'present':1,'moving':2})),b[['label',col]])
    a,b=local('passive/paper-track'),pub('bearings')
    test('paper trajectory',a.iloc[:,:9],b.iloc[:,:9],2e-9)
    test('bearing and concentration',a[b.columns[10:]],b.iloc[:,10:],1e-10)
    q=get(docs/'radio_checks.json')['prism']
    fitted=np.array(q['rows'])[:,6:]
    test('planar solver m',a[[name+'_plane_'+ax if name!='published_model' else name+'_'+ax for name in ['published_model','fixed','lowered','raised'] for ax in 'xy']],fitted,1e-4)
    b=pub('quiet')
    a,b=match(local('passive/quiet-slots'),b,'key sec',len(b))
    cols=list(b.columns[1:])
    test('passive slots',a[cols],b[cols],1e-7)
    a,b=match(local('passive/persistence').rename(columns={'key':'condition'}),pub('trigger'),'metric condition consecutive',36)
    test('trigger counts',a[['seconds','eligible','positive','episodes']],b[['seconds','eligible','marked','starts']])
    print(pd.DataFrame(checks).T)
    inputs=['phase.csv','order.csv','order.json','winding.csv','reentry.csv','reentry-trials.csv','reentry.json','links-csi.csv','schedule.csv','bearings.csv','receivers.csv','quiet.csv','trigger.csv','prism.csv','radio_checks.json']
    dump(folder('comparison')/'measurements.json',dict(results=checks,phase_input_change=dict(entries=n_diff,altered=altered,unique_count_deltas={str(k):int(v) for k,v in delta[delta!=0].items()}),inputs={k:sha(docs/k) for k in inputs}))
if __name__=='__main__':review()
