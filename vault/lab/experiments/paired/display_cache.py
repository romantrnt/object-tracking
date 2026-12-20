"""Recover the time of each DX-001 failure before adding an occlusion cue.
No covariance, visibility or truth data is passed upstream of the producer.
"""
from render import *
from plates_pair import table
PLANS=('mixed-select','first-select','alternate-select','mixed-fast','bias-select','clear-select')
def export(dest):
    src=table('DX-001')
    rows=pd.read_csv(src/'per-draw.csv').query('display_ms == 10 and forecast_ms == 10')
    assert sha(src/'per-draw.csv')==json.loads((src/'manifest.json').read_text())['per-draw.csv']
    out=dest/'source';out.mkdir()
    for key in ('display_cache','paired','wire','tracker','room','render','cadence','evaluate_pair'):
        shutil.copy(Path(__file__).with_name(key+'.py'),out)
    dump(dest/'setup.json',dict(source='DX-001',draws=32,seed=ROOT_NOISE,cases=PLANS,
        display_ms=10,forecast_ms=10,anchor=sha(src/'per-draw.csv'),
        indexing='k is the request tick. All scores compare with k + 1. Final request censored. '
        'Display time is scheduled, prior to CPU losses. The last sample cannot be used. '
        'The variable cue counts blocked AND present instruments at the display tick. '
        'The flag blind refers to this instrument. Neither flag is provided to the estimator.',
        score='A current pose fresh at presentation with centre and tip each <=20 mm and wall hit <=50 mm. '
        'Errors are scored only where the generation stays live. The other errors are internal diagnostics.',
        interventions='Keep current gating. Veto if this line or any occupied line is blocked, available at presentation or delayed by 10 or 100 ms. '
        'No early feedback. Sweep one to ten extra eligible ticks after each gap using local state only. '
        'Use all nonidentity circular shifts as the temporal null. Compare conditional risk at exactly matched rejection counts within each device and draw using uncertainty or time after each gap. '
        'The matched rank control is retrospective, not a controller. No measured CSI synchronization.'))
    data={};g={}
    for d in IDS:data[d],g[d]=samples(d,n=32)
    for name in PLANS:
        c=next(t for t in trial_list() if t.key==name)
        z=simulate(c,IDS,data,g,export=False)
        obs={}
        for d in IDS:
            a=z['trace'][d];x=z['estimate'][d]
            use,_,_=selected(z,d,1)
            p,r=predict(x,data[d]['imu'],1)
            ok,e,_=pose_score(p,r,g[d],1)
            q=rows.query('plan==@name and device_id==@d').sort_values('draw')
            present=np.r_[a['visit'][1:]>0,False]
            blind=np.r_[[blocked(k,d,c.mask) for k in range(1,T)],False]&present
            assert len(q)==32 and (present.sum()==q.present).all()
            assert (use.sum(axis=0)==q.used).all() and ((use&~ok).sum(axis=0)==q.wrong).all()
            for nm,err in zip(['centre_mm','tip_mm','wall_mm'],e[:3]):
                np.testing.assert_allclose(np.nanmax(np.where(use,err,np.nan),axis=0),q['max_'+nm],atol=1e-7)
            assert not (use[-1]).any() and not (use&~present[:,None]).any()
            obs[d]=dict(epoch=a['visit'],present=present,age_ms=a['age']+10,blind=blind,
                        use=use,good=ok,sigma_mm=x['q']*1000,centre_mm=e[0],tip_mm=e[1],wall_mm=e[2],axis_deg=e[3])
            print(name,d,int(use.sum()),int((use&~ok).sum()),flush=True)
        cue=sum(t['blind'].astype('i1') for t in obs.values())
        for d,v in obs.items():
            np.savez_compressed(dest/f'{name}.{d}.npz',cue=cue,**v)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('PG-[a-zA-Z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(parents=True,exist_ok=False)
    export(dest)
