"""Check the held-out calibration numerically and against Fitzpatrick et al. (1998), Eq. 46.
Bootstrap entire draws, preserving common calibration, trajectories and paired methods.
"""
from guard import *
from plates_pair import table
BOOT=601751
def theory(points,targets):
    # Principal axes of the centred cloud. d_k is perpendicular distance to axis k.
    m=points.mean(0)
    basis=np.linalg.eigh((points-m).T@(points-m))[1]
    def perpendicular(x):
        u=((x-m)@basis)**2
        return u.sum(-1,keepdims=True)-u
    d2=perpendicular(targets)
    f2=np.mean(perpendicular(points),axis=0)
    n=len(points)
    return 1000*np.sqrt(3*SIG**2/n*(1+np.sum(d2/f2,axis=1)/3))
def rms(a):return np.sqrt(np.mean(np.array(a)**2))
def compare(src,dest):
    meta=json.loads((src/'setup.json').read_text())
    for k,h in json.loads((src/'manifest.json').read_text()).items():assert sha(src/k)==h
    assert meta['draws']==DRAWS
    reg=pd.read_csv(src/'registration.csv')
    ctrl=pd.read_csv(src/'checks.csv')
    pred=pd.read_csv(src/'expected.csv')
    rows=[]
    for k,p in SITES.items():
        f=theory(p,TARGETS)
        a=pred[pred.layout==k].sort_values('target')
        np.testing.assert_allclose(f,a.rms_mm,rtol=1e-10)
        e=ctrl[ctrl.layout==k].sort_values(['draw','target'])
        e=np.linalg.norm(e[['x_mm','y_mm','z_mm']].values,axis=1).reshape(DRAWS,-1)
        print(k,'RMS / mm fit, targets, Eq.46',*(round(x,3) for x in [rms(reg[reg.layout==k].fit_mm),rms(e),rms(f)]))
        for i in range(len(f)):
            rows.append(dict(layout=k,point=i,principal_mm=f[i],linear_mm=a.rms_mm.iloc[i],trial_rms_mm=rms(e[:,i]),
                p95_mm=np.quantile(e[:,i],.95,method='inverted_cdf'),rms_fit_expectation_mm=1000*np.sqrt((1-2/len(p))*3)*SIG))
    np.testing.assert_allclose(reg.query('layout=="survey"').fit_mm,reg.query('layout=="spread"').fit_mm,rtol=0,atol=1e-8)
    # Additional simulation of the 3D rigid fit, without invoking the trajectory filter.
    # Broadcast SVD on 4,096 fresh clouds, cross-check sign and rotation against SciPy on each first cloud.
    seeds=np.random.default_rng(40699).normal(scale=SIG,size=(4096,4,3))
    for k,world in SITES.items():
        x=poses(world,R0,B0)[None]+seeds
        m=x.mean(1,keepdims=True);v=world.mean(0)
        u,s,w=np.linalg.svd(tr(x-m)@(world-v))
        h=np.broadcast_to(np.eye(3),u.shape).copy()
        h[:,2,2]=np.sign(np.linalg.det(u@w))
        rot=u@h@w
        q,b=fit(world,x[0])
        np.testing.assert_allclose(rot[0].T,q,atol=1e-11)
        fre=1000*rms(norm((x-m)@rot+v-world))
        err=1000*norm((poses(TARGETS,R0,B0)[None]-m)@rot+v-TARGETS)
        print(k,'4096 fits, RMS / mm',round(fre,3),round(rms(err),3))
        for row in rows:
            if row['layout']==k:row.update(fit_4096_mm=fre,target_4096_mm=rms(err[:,row['point']]))
    truth=pd.DataFrame(rows)
    assert (abs(truth.target_4096_mm/truth.principal_mm-1)<.06).all()
    truth.to_csv(dest/'expected.csv',index=False,float_format='%.12g')
    data=pd.read_csv(src/'detail.csv')
    j=pd.read_csv(src/'joint.csv')
    recovery=pd.read_csv(src/'recovery.csv')
    rng=np.random.default_rng(BOOT);groups=rng.integers(0,DRAWS,size=(5000,DRAWS))
    def interval(a):
        assert len(a)==DRAWS
        y=np.array(a)[groups].sum(1)
        return np.quantile(y,[.025,.975],method='inverted_cdf')
    summary=[]
    for (profile,layout,rule),g in data.groupby(['profile','layout','rule']):
        lab=dict(profile=profile,layout=layout,rule=rule)
        def match(x):return x[(x.profile==profile)&(x.layout==layout)&(x.rule==rule)]
        both=match(j);h=match(recovery)
        per=g.groupby('draw').sum(numeric_only=True)
        raw=data.query('profile==@profile and layout==@layout and rule=="fresh"').groupby('draw').sum(numeric_only=True)
        total=per.sum()
        assert (per.wrong+per.correct==per.issued).all()
        assert (per.present>=per.issued).all() and (per.wrong<=raw.wrong).all()
        assert len(both)==DRAWS and not both.draw.duplicated().any()
        saved=raw.wrong-per.wrong
        total_bad=int((per.wrong>0).sum())
        low,high=interval(saved)
        u,v=interval(per.wrong)
        fields=['present','issued','correct','wrong','centre_over','tip_over','wall_over']
        r={k:int(total[k]) for k in fields}
        r.update(sessions_bad=total_bad,saved=int(saved.sum()),lost_good=int((raw.correct-per.correct).sum()),
            saved_low=int(low),saved_high=int(high),wrong_low=int(u),wrong_high=int(v),
            jointly_present=both.present.sum(),jointly_issued=both.issued.sum(),jointly_correct=both.correct.sum(),
            coverage=total.issued/total.present,success=total.correct/total.present,
            hidden_s=(total.present-total.issued)/100,windows=len(h),censored=int(h.first_good_ms.isna().sum()),
            wait_p95_ms=h.first_ms.quantile(.95,interpolation='higher'),
            good_wait_p95_ms=h.first_good_ms.quantile(.95,interpolation='higher'),
            **{'maximum_'+k:g[k].max() for k in ('centre_mm','tip_mm','wall_mm','axis_deg')})
        summary.append({**lab,**r})
    out=pd.DataFrame(summary)
    out.to_csv(dest/'summary.csv',index=False,float_format='%.12g')
    for profile in ['both','second']:
        g=out.query('profile==@profile and layout=="ideal" and rule=="acquire-20"').iloc[0]
        print(profile,'additional hold',g.lost_good,'good samples withheld',g.saved,'errors withheld',g.saved_low,g.saved_high)
    dump(dest/'setup.json',dict(source=src.name,manifest=sha(src/'manifest.json'),
        equation='Fitzpatrick, West & Maurer 1998, DOI 10.1109/42.736021, Eq. 46, 3D RMS from isotropic point localization. '
        '3D localization RMS = sqrt(3)*2 mm. 4096 fresh transforms only, seed 40699. Synthetic observations of four controls. '
        'Linearized covariance from the registration Jacobian is a separate route.',
        bootstrap='5000 draws of 64 indices with replacement from 64 complete noise realizations. Same indices for each device and method. '
        'Percentile interval on totals for an equivalent set of 64 paired sessions, seed 601751. Condition on the fixed path. '
        'A degenerate interval at zero does not exclude rare faults. No independent treatment of timestamps.',
        recovery='Wait to first output and first scored-correct output after the start of a visible live window. First window begins at 10 ms. '
        'Censored windows omitted from good_wait_p95_ms. Display opportunities are per device. Joint counts are per time instant.',
        acceptance='A 20 mm centre and 20 mm tip threshold with a separate 50 mm wall budget. Missing counts, worst errors and maxima are independent checks.'))
    shutil.copy(Path(__file__),dest/'registration.py')
    dump(dest/'manifest.json',{p.name:sha(p) for p in sorted(dest.iterdir()) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    x,y=sys.argv[1:];assert re.fullmatch('GH-[a-zA-Z0-9-]+',x) and re.fullmatch('GR-[a-zA-Z0-9-]+',y)
    dest=ROOT/'runs'/y;dest.mkdir(parents=True,exist_ok=False)
    compare(table(x),dest)
