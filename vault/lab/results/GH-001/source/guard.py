"""Transport PC-001 rules to held-out seeds and a separate frame fit.
Every tool and both optical proxies share one extrinsic frame. RF stays in surveyed room coordinates.
"""
from render import *
from cue_pair import since
import room, scipy
DRAWS=64
NEW={'OT-17':6847291,'OT-42':4193711}
SURVEY=999523
C=np.array([5.,5.,1.5])
SHIFT=np.array([.03,0.,0.])
YAW=.23
SIG=.002
R0=Rotation.from_euler('z',YAW,degrees=True).as_matrix()
B0=C+SHIFT-R0@C
SHAPES=np.array([[-1,-1,-1],[-1,1,1],[1,-1,1],[1,1,-1]])
SITES={'spread':C+SHAPES*[4.,4.,1.15], 'cluster':np.array([1.,1.,1.1])+SHAPES*[.2,.2,.15]}
TARGETS=np.array([[x,y,z] for x in [.3,5,9.7] for y in [.3,5,9.7] for z in [.3,1.5,2.7]])
BINDINGS=['ideal','drift','cluster','spread','survey']
def fit(a,b):
    s=a.mean(0);t=b.mean(0)
    q=Rotation.align_vectors(a-s,b-t)[0].as_matrix()
    assert np.linalg.det(q)>.999999999
    return q,s-q@t
def expectation(points,targets):
    # Small-angle target variance. The linear model at mean m is t - skew(x - m) * theta.
    m=points.mean(axis=0)
    jac=lambda x:np.concatenate([np.broadcast_to(np.eye(3),(len(x),3,3)),-sf.skew(x-m)],axis=2)
    G=jac(points).reshape(-1,6);H=jac(targets)
    cov=SIG**2*np.linalg.inv(G.T@G)
    out=np.sqrt(np.trace(H@cov@tr(H),axis1=1,axis2=2))
    assert np.min(out)>=np.sqrt(3/len(points))*SIG*(1-1e-10)
    return out
def poses(points,r,b):return points@r.T+b
def survey(dest):
    rng=np.random.default_rng(SURVEY)
    eps=rng.normal(scale=SIG,size=(DRAWS,4,3))
    maps={};records=[];preds=[];checks=[];points={}
    for key,world in SITES.items():
        pred=expectation(world,TARGETS)
        for i,(p,sd) in enumerate(zip(TARGETS,pred)):
            preds.append(dict(layout=key,target=i,x=p[0],y=p[1],z=p[2],rms_mm=sd*1000))
        r,b=fit(world,poses(world,R0,B0))
        np.testing.assert_allclose(poses(poses(TARGETS,R0,B0),r,b),TARGETS,atol=1e-11,rtol=0)
    for name in BINDINGS:
        q=[];v=[]
        if name in ['cluster','spread','survey']:
            fixed=SITES['spread' if name=='survey' else name]
            labels=fixed+(SHIFT if name=='survey' else np.zeros(3))
            obs=poses(fixed,R0,B0)[None]+eps
            points[name+'_optical']=obs
            points[name+'_labels']=labels
        for j in range(DRAWS):
            fre=np.nan
            if name=='ideal':r,b=np.eye(3),np.zeros(3)
            elif name=='drift':r,b=R0,B0
            else:
                a,t=fit(labels,obs[j])
                fre=1000*math.sqrt(np.mean(norm(poses(obs[j],a,t)-labels)**2))
                r,b=a@R0,a@B0+t
            q.append(r);v.append(b)
            e=poses(TARGETS,r,b)-TARGETS
            angle=np.rad2deg(Rotation.from_matrix(r).magnitude())
            records.append(dict(layout=name,draw=j,fit_mm=fre,targets_rms_mm=1000*np.sqrt(np.mean(norm(e)**2)),
                                targets_max_mm=1000*max(norm(e)),angle_deg=angle))
            for i,h in enumerate(e):
                checks.append(dict(layout=name,draw=j,target=i,x_mm=h[0]*1000,y_mm=h[1]*1000,z_mm=h[2]*1000))
        maps[name]=(np.array(q),np.array(v))
        points[name+'_R'],points[name+'_t']=maps[name]
    # An erroneous common survey translation cannot change a centred fit residual.
    np.testing.assert_allclose(maps['survey'][0],maps['spread'][0],rtol=0,atol=5e-14)
    np.testing.assert_allclose(maps['survey'][1]-maps['spread'][1],np.tile(SHIFT,(DRAWS,1)),rtol=0,atol=2e-14)
    np.savez_compressed(dest/'correspondences.npz',**points,check_m=TARGETS)
    for file,rows in [('registration',records),('expected',preds),('checks',checks)]:
        pd.DataFrame(rows).to_csv(dest/(file+'.csv'),index=False,float_format='%.12g')
    return maps
def observations(data,r,b):
    # Transform every optical observation including its noise. Do not change the instrument IMU or RF.
    out={}
    for d in IDS:
        a=data[d].copy()
        for sensor in ['camera','sweep']:
            p=sensor+'_p';q=sensor+'_r'
            a[p]=np.einsum('nij,tnj->tni',r,a[p])+b[None]
            a[q]=r[None]@a[q]
        out[d]=a
    return out
def evaluate(dest,maps):
    scores=[];joint=[];starts=[];control=[]
    old=room.ROOT_NOISE
    room.ROOT_NOISE=NEW
    try:
        pairs={d:samples(d,n=DRAWS,shift=17) for d in IDS}
    finally:room.ROOT_NOISE=old
    raw={d:pairs[d][0] for d in IDS}
    g={d:pairs[d][1] for d in IDS}
    for profile in ['both','second']:
        c=Experiment(profile,profile=profile,budget='common',mask='reverse',fast_optics=True,on_demand=True)
        for layout,(r,b) in maps.items():
            data=observations(raw,r,b)
            z=simulate(c,IDS,data,g)
            together={}
            diagnostic={}
            for d in IDS:
                a=z['trace'][d];x=z['estimate'][d]
                use,_,_=selected(z,d,1)
                p,rot=predict(x,data[d]['imu'],1)
                ok,e,geom=pose_score(p,rot,g[d],1)
                live=np.r_[a['visit'][1:]>0,False]
                blind=lambda d:np.r_[[blocked(k,d,c.mask) and bool(visit(profile,d,k)) for k in range(1,T)],False]
                own=blind(d);both=own|blind(B if d==A else A)
                elapsed=since(use)
                policies={'fresh':use,'acquire-20':use&(elapsed>=2),'sd-7':use&(x['q']<=.007),
                     'device-0':use&~own[:,None],'room-0':use&~both[:,None]}
                diag=dict(live=live,blocked=own,sigma_mm=x['q']*1000,epoch=a['visit'],eligible=use,
                          centre_mm=e[0],tip_mm=e[1],wall_mm=e[2],axis_deg=e[3])
                diagnostic.update({d+'_'+k:v for k,v in diag.items()})
                for rule,keep in policies.items():
                    assert not (keep&~live[:,None]).any()
                    if rule not in together:together[rule]=[]
                    together[rule].append((keep,live,ok))
                    start=keep&~np.vstack([np.zeros((1,DRAWS),bool),keep[:-1]])
                    for j in range(DRAWS):
                        k=keep[:,j];right=k&ok[:,j];bad=k&~ok[:,j]
                        row=dict(profile=profile,layout=layout,device_id=d,rule=rule,draw=j,
                             present=live.sum(),issued=k.sum(),correct=right.sum(),wrong=bad.sum(),
                             visible_loss=(use[:,j]&~k&~own).sum(),starts=start[:,j].sum(),
                             centre_over=(k&~(e[0][:,j]<=20)).sum(),
                             tip_over=(k&~(e[1][:,j]<=20)).sum(),wall_over=(k&~(e[2][:,j]<=50)).sum())
                        for tag,err in zip(('centre_mm','tip_mm','wall_mm','axis_deg'),e):
                            row[tag]=maximum(err[:,j],k)
                            row['p95_'+tag]=np.quantile(err[k,j],.95,method='inverted_cdf')
                        scores.append(row)
                    # First next valid result during each live visible window and first next accurate result.
                    vis=live&~own
                    for i in np.flatnonzero(vis&~np.r_[False,vis[:-1]]):
                        end=next((k for k in range(i+1,T) if not vis[k]),T)
                        for j in range(DRAWS):
                            first=lambda m:10*(np.flatnonzero(m)[0]) if m.any() else None
                            m=keep[i:end,j]
                            starts.append(dict(profile=profile,layout=layout,device_id=d,rule=rule,draw=j,
                                start_ms=(i+1)*10,window_ms=(end-i)*10,first_ms=first(m),
                                first_good_ms=first(m&ok[i:end,j])))
            for rule,vals in together.items():
                (a,x,h),(b,y,i)=vals
                for j in range(DRAWS):
                    k=a[:,j]&b[:,j]
                    joint.append(dict(profile=profile,layout=layout,rule=rule,draw=j,present=(x&y).sum(),
                                      issued=k.sum(),correct=(k&h[:,j]&i[:,j]).sum()))
            np.savez_compressed(dest/(profile+'-'+layout+'.npz'),**diagnostic)
            print(profile,layout,'done',flush=True)
    for file,rows in [('detail',scores),('joint',joint),('recovery',starts)]:
        pd.DataFrame(rows).to_csv(dest/(file+'.csv'),index=False,float_format='%.12g')
def main(dest):
    dump(dest/'setup.json',dict(draws=DRAWS,seed=NEW,scipy=scipy.__version__,numpy=np.__version__,
        survey_seed=SURVEY,phase_shift_ms=170,frame_yaw_deg=YAW,centre_shift_m=SHIFT.tolist(),
        pose='Frame error affects camera and receiver optical estimates. Independent radio reference. '
        'A single estimated correction per draw covers both devices and both visits from start to end. '
        'The common correction is external and treated as certain by the filter.',
        profiles='Both stay. Or OT-42 stays and OT-17 leaves twice. The single additional blockage affects OT-42. '
        'First target at 10 ms. Scores use 10 ms forecast and 10 ms presentation on current evidence. No host delay.',
        controls='Fresh, 20 ms after any fresh interruption, tip covariance trace root <=7 mm, perfect veto for device or room.',
        calibration='Four corresponding 3D points with independent 2 mm optical axis noise. '
        'Cluster and spread use identical errors. Survey adds the systematic translation to the labels of spread. '
        'Score independent exact controls on the 3 x 3 x 3 grid. Optical targets never enter the IMU filter.',
        design=sha(Path(__file__).with_name('guard.md')),cohort='Held-out deterministic trajectory phase and seeds, same motion family and noise law as PC-001.'))
    out=dest/'source';out.mkdir()
    for key in ('guard.py','guard.md','paired.py','room.py','tracker.py','render.py','cue_pair.py','wire.py','evaluate_pair.py','cadence.py'):
        shutil.copy(Path(__file__).with_name(key),out)
    maps=survey(dest)
    evaluate(dest,maps)
    dump(dest/'manifest.json',{str(p.relative_to(dest)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()})
    print('Sealed',dest.name,sha(dest/'manifest.json'))
if __name__=='__main__':
    key=sys.argv[1];assert re.fullmatch('GH-[a-zA-Z0-9-]+',key)
    dest=ROOT/'runs'/key;dest.mkdir(parents=True,exist_ok=False)
    main(dest)
