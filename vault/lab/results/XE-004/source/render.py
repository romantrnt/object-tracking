"""Matched predictions for a scheduled output. Pose time, evidence and simulated display time stay distinct."""
from evaluate_pair import *
from dataclasses import replace
def trial_list():
    for mask in ['clear','mixed']:
        for policy in ('tandem','fast','select','off'):
            yield Experiment(mask+'-'+policy,mask=mask,budget='common',fast_optics=policy!='tandem',
             rf='off' if policy=='off' else 'clean',on_demand=policy=='select')
    for profile in ('first','second','alternate','joint'):
        yield Experiment(profile+'-select',profile=profile,mask='mixed',budget='common',fast_optics=True,on_demand=True)
    for policy in ('fast','select'):
        yield Experiment('bias-'+policy,budget='common',fast_optics=True,rf='bias',on_demand=policy=='select')
def predict(x,u,steps):
    # Last completed IMU interval only. Hold the measured gyro without bias correction.
    dt=DT*steps
    return x['p']+dt*x['v'],x['r']@sf.rot_jac(dt*u[...,3:])[0]
def pose_score(p,r,y,display):
    truth=lambda k:y[k][display:display+T,None]
    tip=p+r@TIP
    ray=r[...,1]
    wall=hit(tip,ray)
    errs=[1000*norm(p-truth('p')),1000*norm(tip-truth('tip')),1000*norm(wall-truth('wall')),
       np.rad2deg(np.arccos(np.clip((ray*truth('axis')).sum(-1),-1,1)))]
    ok=(errs[0]<=20)&(errs[1]<=20)&(errs[2]<=50)
    return ok,errs,(tip,wall)
def selected(z,d,display):
    a=z['trace'][d]
    m=z['errors'][d]
    age=a['age'][:,None]+10*display
    fresh=m['current']&(age<=30)
    # A local leave/rejoin control cancels a pending draw at presentation time.
    # No later observations can improve the state. End of the record censors pending work.
    same=np.zeros(T,bool);same[:T-display]=(a['visit'][display:]==a['visit'][:T-display])&(a['visit'][display:]>0)
    return fresh&same[:,None],(m['current']&~fresh),fresh&~same[:,None]
def analyse(out,c,z,data,g):
    scores=[];joint=[];streams=[];opportunities=[]
    for display,forecast in [(1,0),(1,1),(2,0),(2,1),(2,2)]:
        alive=[];correct=[];present=[]
        for d in IDS:
            a=z['trace'][d];m=z['errors'][d];x=z['estimate'][d];u=data[d]['imu']
            use,late,stale=selected(z,d,display)
            p,r=predict(x,u,forecast)
            ok,errors,geom=pose_score(p,r,g[d],display)
            alive.append(use);correct.append(ok)
            present.append(np.r_[a['visit'][display:]>0,np.zeros(display,bool)])
            assert not (use&~np.isfinite(errors[0])).any()
            if forecast==0:
                assert np.array_equal(x['p'],p,equal_nan=True)
                np.testing.assert_allclose(x['r'],r,rtol=0,atol=1e-15)
            for j in range(use.shape[1]):
                mask=use[:,j];failure=mask&~ok[:,j]
                row=dict(plan=c.key,device_id=d,draw=j,display_ms=10*display,forecast_ms=10*forecast,
                   present=int(present[-1].sum()),current=m['current'][:,j].sum(),age_lost=late[:,j].sum(),
                   cancelled=stale[:-display,j].sum(),end=stale[-display:,j].sum(),used=mask.sum(),
                   wrong=failure.sum(),no_hit=(mask&~np.isfinite(errors[2][:,j])).sum(),
                   starts=np.sum(mask&~np.r_[False,mask[:-1]]),
                   hidden_peak_mm=maximum(m['tip_mm'][:,j],(np.arange(T)>=168)&(np.arange(T)<368)))
                assert sum(row[k] for k in ('age_lost','cancelled','end','used'))==row['current']
                for k,e in zip(('centre_mm','tip_mm','wall_mm','axis_deg'),errors):
                    q=e[mask,j];v=q[np.isfinite(q)]
                    row['max_'+k]=max(v,default=np.nan)
                    row['p95_'+k]=np.quantile(v,.95,method='inverted_cdf') if len(v) else np.nan
                for k,e,limit in zip(('centre','tip','wall'),errors[:3],[20,20,50]):
                    row['bad_'+k]=int(sum(mask&~(e[:,j]<=limit)))
                scores.append(row)
            if display==1:
                for k in range(T):
                    streams.append((c.key,d,k,10*forecast,a['visit'][k],a['age'][k],int(use[k,0]),
                       *(v[k,0] for v in errors),*(v[k,0,h] for v in geom for h in range(v.shape[2]))))
        for j in range(alive[0].shape[1]):
            both=alive[0][:,j]&alive[1][:,j]
            joint.append(dict(plan=c.key,draw=j,display_ms=10*display,forecast_ms=10*forecast,
              present=sum(present[0]&present[1]),both=both.sum(),both_ok=sum(both&correct[0][:,j]&correct[1][:,j])))
    for d in IDS:
        timing=z['trace'][d]
        opportunities.append(dict(plan=c.key,device_id=d,**z['summary'][d],range_routed=int(sum(timing['rf']))))
    return scores,joint,streams,opportunities
def summarise(detail):
    group=['plan','device_id','display_ms','forecast_ms'];out=[]
    for k,v in detail.groupby(group):
        r=dict(zip(group,k));r.update(draws=len(v),any_bad=int(sum(v.wrong>0)),median_hidden_mm=v.hidden_peak_mm.median())
        for col in ['present','current','used','wrong','age_lost','cancelled','end','starts','bad_centre','bad_tip','bad_wall','no_hit']:r[col]=v[col].sum()
        for col in ['centre_mm','tip_mm','wall_mm','axis_deg']:
            r['max_'+col]=v['max_'+col].max()
            r['median_p95_'+col]=v['p95_'+col].median()
        out.append(r)
    return pd.DataFrame(out)
def main(dest,n=32):
    plans=list(trial_list())
    dump(dest/'assumptions.json',dict(started=datetime.datetime.now(datetime.timezone.utc).isoformat(),draws=n,seed=ROOT_NOISE,
        cases=list(map(asdict,plans)),display_ms=[10,20],present='Visits at the scheduled presentation tick. Last 1 or 2 poses are censored. Reject a changed generation.',
        age='current producer sample with evidence at most 30 ms old at use, before CPU deadline. No late recycling.',
        forecast='hold pose or advance centre using estimated velocity and apply the latest measured angular rate in body axes. No future IMU, optical or RF samples. No correction of the gyro.',
        score='centre and tip <=20 mm, valid bounded wall <=50 mm. Angle reported separately. Score at presentation, independently for both devices.',
        limits='Synthetic 10 ms lattice. No queue or graphics measurement. No display time assumed known by the physical device.'))
    src=dest/'source';src.mkdir()
    for p in [*Path(__file__).parent.glob('*.py'),ROOT/'src/common.py',ROOT/'src/sqrt_filter.py']:
        shutil.copy(p,src/p.name)
    data={};g={};agg=[];combined=[];streams=[];cost=[]
    for d in IDS:data[d],g[d]=samples(d,n=n)
    for c in plans:
        z=simulate(c,IDS,data,g,export=True)
        a,b,s,m=analyse(dest,c,z,data,g)
        agg.extend(a);combined.extend(b);streams.extend(s);cost.extend(m)
        if c.key in ('clear-select','mixed-select','first-select','alternate-select'):store_run(dest/c.key,z,c,IDS)
        print(c.key,[(v['device_id'],v['radio'],v['range_routed'],v['transitions']) for v in m],flush=True)
    table=pd.DataFrame(agg)
    for name,rows in [('per-draw',table),('joint',pd.DataFrame(combined)),('summary',summarise(table)),('work',pd.DataFrame(cost))]:
        rows.to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    pd.DataFrame(streams,columns='plan device_id k forecast_ms visit age_ms use centre_mm tip_mm wall_mm axis_deg x y z wall_x wall_z'.split()).to_csv(dest/'scheduled.csv.gz',
        index=False,float_format='%.12g',compression=dict(method='gzip',mtime=0))
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('DX-[a-zA-Z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    main(dest)
