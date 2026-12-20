"""Predefined causal and negative-control trials. Use one new output ID per run."""
from paired import *
import datetime,json,time,re
from cadence import phases
from tracker import W
from wire import LIVE,BRIDGE
def plans():
    E=Experiment
    for mask in ['clear','mixed']:
        for budget in ['enough','reserved','priority','phase','common']:
            yield E(mask+'-'+budget,budget=budget,mask=mask),IDS
            if budget in ('enough','common'):
                for d in IDS:yield E(mask+'-'+budget+'-'+d,budget=budget,mask=mask),(d,)
    for profile in ('first','second','alternate','joint'):
        yield E('visits-'+profile,profile=profile,budget='common'),IDS
        for d in IDS:yield E('visits-'+profile+'-'+d,profile=profile,budget='common'),(d,)
    yield E('visits-reordered',profile='first',budget='common',reverse=True),IDS
    yield E('visits-elastic',profile='first',budget='elastic'),IDS
    yield E('roles-reversed',mask='reverse',budget='common'),IDS
    for rf in ['bias_open','bias','off']:yield E('mixed-'+rf,budget='common',rf=rf),IDS
    # Record order is deliberately untrustworthy. To keep the comparison paired, use the first draw for all five.
    for name in ('order','coded','erased','degraded','swap'):
        yield E('identity-'+name,budget='enough',mask='clear',blind_sweep=True,rf='off',
                optics='order' if name=='order' else 'coded',codes=name if name in ('swap','erased','degraded') else 'ok'),IDS
    yield E('identity-overlap',budget='common',mask='clear',physical_overlap=True),IDS
    for label in ('one','two','cir'):
        for k in range(8):yield E('transfer-'+label+'-'+str(k),budget='common',rf=label,segment=k),IDS

def maximum(a,mask):
    f=a[mask&np.isfinite(a)]
    return np.max(f) if len(f) else np.nan
def metrics(cfg,enabled,z,g):
    a,b,c=[],[],[]
    for d in enabled:
        e=z['errors'][d];other=B if d==A else A
        x=z['estimate'][d];trc=z['trace'][d];n=e['issued'].shape[1]
        present=trc['visit']>0
        trace=np.arange(T)
        crossing=(trace>=168)&(trace<368)&present
        # Wrong-basin diagnostic. An ID error and a biased estimate near another body are distinct.
        closer=1000*norm(x['p']-g[other]['p'][:T,None])<e['centre_mm']
        true_ray=g[d]['wall'][:T]
        for j in range(n):
            rec=dict(plan=cfg.key,device_id=d,draw=j)
            eligible=present&np.isfinite(e['centre_mm'][:,j])
            issue=e['issued'][:,j];current=e['current'][:,j]
            accepted=issue&e['wall_valid'][:,j]
            bad=issue&~e['good'][:,j]
            drawn=current&e['wall_valid'][:,j]
            new=drawn&~np.r_[False,drawn[:-1]]
            visible=present&~np.array([blocked(k,d,cfg.mask) for k in range(T)])
            rec.update(present=int(present.sum()),current=int(current.sum()),predicted=int(sum(issue&~current)),
                unavailable=int(sum(present&~issue)),issued=int(issue.sum()),wrong_issued=int(bad.sum()),
                issued_closer_other=int(sum(issue&closer[:,j])),lost_visible=int(sum(visible&~current)),
                wrong_current=int(sum(current&bad)),drawn=int(drawn.sum()),segments=int(new.sum()),
                bad_drawn=int(sum(drawn&bad)),tip_bad=int(sum(issue&(e['tip_mm'][:,j]>20))),
                centre_bad=int(sum(issue&(e['centre_mm'][:,j]>20))),outside=int(sum(issue&~accepted)),
                coherent=int(sum(issue&e['good'][:,j])),gap_evaluable=int(sum(crossing&eligible)))
            for name in ('centre_mm','tip_mm','angle_deg','axis_deg','wall_mm'):
                v=e[name][:,j]
                for label,keep in [('issued',issue),('diagnostic',eligible),('gap',crossing&eligible)]:
                    rec[label+'_max_'+name]=maximum(v,keep)
                rec['issued_p95_'+name]=np.quantile(v[issue&np.isfinite(v)],.95,method='inverted_cdf') if issue.any() and np.isfinite(v[issue]).any() else np.nan
            a.append(rec)
            # Recovery times use scored truth only after the causal decisions have been made.
            for k in range(T):
                if not present[k] or not visible[k]:continue
                if k and visible[k-1] and trc['visit'][k]==trc['visit'][k-1]:continue
                later=np.flatnonzero(~visible[k:]|(trc['visit'][k:]!=trc['visit'][k]))
                end=T if not len(later) else k+later[0]
                right=current[k:end]&e['good'][k:end,j]
                first=np.flatnonzero(current[k:end]);good=np.flatnonzero(right)
                streak=np.flatnonzero(np.convolve(right.astype(int),np.ones(5,int),mode='valid')==5) if end-k>=5 else []
                b.append(dict(plan=cfg.key,device_id=d,draw=j,visit=trc['visit'][k],start_ms=k*10,duration_ms=(end-k)*10,
                  first_current_ms=first[0]*10 if len(first) else np.nan,first_good_ms=good[0]*10 if len(good) else np.nan,
                  five_confirmed_ms=(streak[0]+4)*10 if len(streak) else np.nan,
                  later_bad=int(sum(bad[k+streak[0]+5:end]&current[k+streak[0]+5:end])) if len(streak) else np.nan))
    if len(enabled)==2:
        joint=(z['trace'][A]['visit']>0)&(z['trace'][B]['visit']>0)
        for j in range(n):
            u,v=[z['errors'][d] for d in IDS]
            issued=joint&u['issued'][:,j]&v['issued'][:,j]
            live=joint&u['current'][:,j]&v['current'][:,j]
            correct=u['good'][:,j]&v['good'][:,j]
            c.append(dict(plan=cfg.key,draw=j,both_present=joint.sum(),both_available=issued.sum(),both_current=live.sum(),
                          both_good_issued=sum(issued&correct),both_good_current=sum(live&correct)))
    return a,b,c
def digest(z,d):
    h=hashlib.sha256()
    for kind in ['trace','estimate','errors']:
        for k,val in sorted(z[kind][d].items()):
            if k in ('expired','received','rf','wrong'):continue
            h.update(k.encode());h.update(val.tobytes())
    return h.hexdigest()
def compare(out):
    a=pd.read_csv(out/'per-draw.csv')
    x=pd.read_csv(out/'streams.csv')
    assert not x.duplicated(['plan','device_id']).any()
    index=x.set_index(['plan','device_id']).digest
    dif=[]
    for name in ('clear-enough','clear-common','mixed-enough','mixed-common','visits-first','visits-second','visits-alternate','visits-joint'):
        for d in IDS:
            solo=name+'-'+d
            get=lambda k:index.at[(k,d)]
            dif.append(dict(pair=name,solo=solo,device_id=d,exact=get(name)==get(solo)))
    for d in IDS:
        dif.append(dict(pair='visits-first',solo='visits-reordered',device_id=d,exact=get('visits-first')==get('visits-reordered')))
    pd.DataFrame(dif).to_csv(out/'parity.csv',index=False)
    assert all(q['exact'] for q in dif),[q for q in dif if not q['exact']]
    summary=a.groupby(['plan','device_id']).median(numeric_only=True).drop(columns='draw').reset_index()
    summary.to_csv(out/'schedule-scores.csv',index=False,float_format='%.12g')
    print('Equivalent complete series',len(dif))
def main(dest,draws=32):
    work=list(plans());assert len({c.key for c,_ in work})==len(work)
    transfer=ROOT/'runs/MT-002/schedule.csv'
    if not transfer.exists():transfer=ROOT/'results/MT-002/schedule.csv'
    assert transfer.exists()
    start=time.monotonic()
    dump(dest/'assumptions.json',dict(draws=draws,started=datetime.datetime.now(datetime.timezone.utc).isoformat(),
         grid_s=DT,ticks=T,root=ROOT_NOISE,visits=VISITS,symbols=SYMBOL,optics=CONTRASTS,centre=NODES,tag=TAG,tip=TIP,
         age_us=[LIVE,BRIDGE],history_ticks=W,schedule_sha256=sha(transfer),schedule_only='MILUV times, no measured radio values in this simulation',
         cases=[dict(**asdict(c),devices=enabled) for c,enabled in work]))
    snap=dest/'source';snap.mkdir()
    for f in [*Path(__file__).parent.glob('*.py'),ROOT/'src/common.py',ROOT/'src/sqrt_filter.py',Path(__file__).with_name('design.md')]:
        shutil.copyfile(f,snap/f.name)
    phases().to_csv(dest/'phase-scan.csv',index=False)
    data={};g={};first={}
    for d in IDS:
        data[d],g[d]=samples(d,draws)
        first[d]={k:v[:,:1] for k,v in data[d].items()}
        np.savez_compressed(dest/(d+'-observations.npz'),**data[d])
        np.savez_compressed(dest/(d+'-truth.npz'),**g[d])
    scores=[];transfer_rows=[];joint=[];recovery=[];streams=[]
    for order,(cfg,enabled) in enumerate(work,1):
        radio=radio_slots(transfer,cfg.rf,cfg.segment) if cfg.key.startswith('transfer-') else None
        sig=first if cfg.key.startswith('identity-') else data
        details=cfg.key in ('visits-first','visits-second','visits-alternate','visits-joint','mixed-common','clear-common','clear-reserved','clear-phase',
                        'mixed-bias_open','identity-order','identity-coded','identity-erased','identity-degraded','identity-swap','identity-overlap','transfer-one-0')
        z=simulate(cfg,enabled,sig,g,measured=radio,export=details)
        if details:store_run(dest/cfg.key,z,cfg,enabled,signals=cfg.key in ('mixed-common','visits-first'))
        a,b,c=metrics(cfg,enabled,z,g)
        scores.extend(a);recovery.extend(b);joint.extend(c)
        for d in enabled:streams.append(dict(plan=cfg.key,device_id=d,digest=digest(z,d),**z['summary'][d]))
        print(order,len(work),cfg.key,'elapsed',round(time.monotonic()-start,1),'wrong input',sum(z['summary'][d]['wrong_input'] for d in enabled),flush=True)
    for name,rows in [('per-draw',scores),('recovery',recovery),('joint',joint),('streams',streams)]:
        pd.DataFrame(rows).to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    compare(dest)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1]
    assert re.fullmatch('DP-[A-Za-z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    main(dest)
