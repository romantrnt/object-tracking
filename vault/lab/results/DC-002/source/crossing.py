"""Shared-camera exposures on and between crossings. Same inputs across association policies."""
from evaluate_pair import *
from corroborate import Check
from dataclasses import replace
def conditions():
    for s in range(4):
        for physical in (False,True):yield f'shift-{s}-'+('hide' if physical else 'see'),s,physical,'ok','coded',{},'clear'
    for code in ('ok','erased','swap'):
        for policy in ('coded','confirm','repair','assign'):
            yield code+'-'+policy,2,True,code,policy,{},'clear'
    for state,flags in [('sweep_gap',dict(missing=(200,360))),('local_error',dict(sweep_bias=(.12,.00,.00)))]:
        for policy in ('coded','confirm'):yield state+'-'+policy,2,True,'ok',policy,flags,'clear'
    for policy in ('coded','confirm','repair','assign'):
        yield 'shared_loss-'+policy,2,True,'ok',policy,{},'mixed'
    # Deliberately break the premise that the reference binds physical identity independently.
    yield 'both_swapped',2,True,'swap','confirm',dict(exchange=True),'clear'
def main(dest,n=32):
    work=list(conditions())
    dump(dest/'assumptions.json',dict(started=datetime.datetime.now(datetime.timezone.utc).isoformat(),draws=n,root=ROOT_NOISE,
         rows=['case','phase shift (ticks)','overlap masks','code','policy','sweep change','visibility'],conditions=work,
         scope='All labels simulated. Associate each camera centre with a bound sweep pose only after its 20 ms delivery. Gate at 60 mm + 2 m/s times capture span. Reject nonunique matches.'))
    src=dest/'source';src.mkdir()
    for p in [*Path(__file__).parent.glob('*.py'),ROOT/'src/common.py',ROOT/'src/sqrt_filter.py']:
        shutil.copy(p,src/p.name)
    start=time.monotonic();g={};data={};seen={};scores=[];joint=[];rec=[];sums=[];audit=[]
    for index,(case,s,physical,code,policy,flags,mask) in enumerate(work,1):
        for d in IDS:data[d],g[d]=samples(d,n=n,shift=s)
        overlap=merged(g[A],g[B])
        sampled=np.flatnonzero(overlap&(np.arange(T)%4==2))
        # A one-draw control in DP-001 was between exposures. A shift of two ticks must hit each crossing.
        if s==0:assert len(sampled)==0
        if s==2:assert np.array_equal(sampled,[22,262,502,742])
        if s not in seen:
            seen[s]=sampled.tolist()
            np.savez_compressed(dest/f'cross-{s}.npz',merged=overlap,**{d:projection(g[d]) for d in IDS})
        cfg=Experiment(case,budget='common',mask=mask,codes=code,physical_overlap=physical)
        selected=case in ('shift-2-hide','swap-coded','swap-confirm','erased-repair','both_swapped','shared_loss-confirm')
        def solve(sig,at,ndraws):
            check=Check(policy,**flags)
            z=simulate(cfg,IDS,sig,g,export=selected and at==0,frontend=check)
            if selected and at==0:store_run(dest/case,z,cfg,IDS)
            a,b,c=metrics(cfg,IDS,z,g)
            for row in a+b+c:row['draw']+=at
            scores.extend(a);joint.extend(c);rec.extend(b)
            choices=Counter(l[4] for l in check.log)
            for d in IDS:
                sums.append(dict(plan=case,device_id=d,first_draw=at,draws=ndraws,covered_frames=len(sampled),digest=digest(z,d),**z['summary'][d],**choices))
                if case not in ('swap-coded','both_swapped'):assert not z['summary'][d]['wrong_input']
            audit.extend([(case,at,ndraws,*l) for l in check.log])
            print(index,len(work),case,at,ndraws,round(time.monotonic()-start,2),len(sampled),dict(choices),flush=True)
        try:solve(data,0,n)
        except RuntimeError as problem:
            if 'heterogeneous assignments' not in str(problem):raise
            print('Splitting',case,'per draw',flush=True)
            for j in range(n):
                solve({d:{name:value[:,j:j+1] for name,value in stream.items()} for d,stream in data.items()},j,1)
        pd.DataFrame(scores[-2*n:]).to_csv(dest/(case+'.scores.csv'),index=False,float_format='%.12g')
    assert len(scores)==len(work)*n*2 and not pd.DataFrame(scores).duplicated(['plan','device_id','draw']).any()
    for name,rows in [('per-draw',scores),('streams',sums),('joint',joint),('recovery',rec)]:
        pd.DataFrame(rows).to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    pd.DataFrame(audit,columns='plan first_draw draws tick observation decoded chosen decision worst_nearest_m'.split()).to_csv(dest/'association.csv',index=False)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('DC-[a-zA-Z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(exist_ok=False,parents=True)
    main(dest)
