"""An independent point-localization study in SI. No upstream imports."""
import itertools
import numpy as np
import pandas as pd
from common import RUN,REPO,NODES,TAG,TIP,get,dump,folder,norm,unit,mv,tr,skew

I=np.eye(3)
PLANES=np.array([.65,1.5,2.5])
AX=(np.arange(40)+.5)*.25

def grid(z):
    return np.array([(x,y,h) for h in z for y in AX[::-1] for x in AX])

def occulted(a,b,centre=(5.,3.4,1.2),half=(3.,.035,1.2)):
    """Closed box versus a segment by separating axes, including zero-length segments."""
    c=np.asarray(centre)
    h=np.asarray(half)
    m=(a+b)*.5-c
    u=(b-a)*.5
    box=(np.abs(m)<=h+np.abs(u)+1e-12).all(-1)
    # Project to each of the three cross products of segment and coordinate axes.
    axes=np.abs(np.cross(m,u))
    extent=np.roll(h,1)*np.roll(np.abs(u),-1,axis=-1)+np.roll(h,-1)*np.roll(np.abs(u),1,axis=-1)
    return box & (axes<=extent+1e-12).all(-1)

def information(points,stations=NODES):
    rel=points[:,None,:]-stations
    dist=norm(rel)
    assert np.all(dist>0)
    u=rel/dist[...,None]
    a=skew(u)/dist[...,None,None]
    return tr(a)@a, u[...,None]@u[...,None,:]

def sensitivity(info):
    # RMS lower bound for 1 mrad independent bearings (mm) or unit range noise.
    s=np.linalg.svdvals(info)
    valid=s[...,2]>s[...,0]*1e-10
    return np.sqrt(np.sum(np.divide(1,s,out=np.full_like(s,np.inf),where=valid[...,None]),axis=-1))

def four(mat,visible=None):
    """Minimize the inverse trace using the adjugate identity for a 3 x 3 matrix."""
    best=np.full(len(mat),np.inf)
    selected=np.zeros((len(mat),4),dtype=np.int8)
    for ids in itertools.combinations(range(mat.shape[1]),4):
        a=mat[:,ids].sum(axis=1)
        trace=np.trace(a,axis1=1,axis2=2)
        cost=(trace**2-(a*a).sum(axis=(1,2)))/(2*np.linalg.det(a))
        choose=(cost<best)&(cost>0)
        if visible is not None:choose&=visible[:,ids].all(-1)
        best[choose]=cost[choose]
        selected[choose]=ids
    return np.sqrt(best),selected

def survey():
    out=folder('geometry')
    source=get(REPO/'docs/survey.json')
    p=grid(np.arange(.125,3,.25))
    keep=~occulted(p,p)
    assert keep.sum()==18960
    clear=~occulted(p[:,None],NODES)
    common=keep&clear[:,:4].all(-1)
    assert common.sum()==6442
    s=grid(PLANES)
    outside=~occulted(s,s)
    visible=~occulted(s[:,None],NODES)
    rows=[]
    for z,spec in zip(PLANES,get(REPO/'docs/layouts.json')['slices']):
        valid=(s[:,2]==z)&outside
        for ids,counts in zip([[0,2],[0,1,2,3]],spec['counts']):
            n=visible[valid][:,ids].sum(-1)
            assert np.bincount(n,minlength=len(counts)).tolist()==counts
            rows.append([z,len(ids),len(n),sum(n>=2),sum(n<2)])
        rows.append([z,9,valid.sum(),(visible[valid].sum(-1)>=6).sum(),(visible[valid].sum(-1)<6).sum()])
    pd.DataFrame(rows,columns='height_m nodes exterior pass_count below_count'.split()).assign(
        required_paths=[2,2,6]*3).to_csv(out/'visibility.csv',index=False)
    b,r=information(p)
    baseline=(b[:,:8]*clear[:,:8,None,None]).sum(1)
    sweep=[]
    for x,y in itertools.product([1,3,5,7,9],repeat=2):
        val=[]
        for cy in [y,10-y]:
            cam=np.array([[x,cy,2.9]])
            info=information(p,cam)[0][:,0]
            info[occulted(p,cam[0])]=0
            val.append(np.percentile(sensitivity((baseline+info)[keep]),95))
        sweep.append([x,y,*val,max(val)])
    sweep=pd.DataFrame(sweep,columns='x y screen_mm mirrored_mm worst_mm'.split())
    sweep.to_csv(out/'ceiling.csv',index=False)
    opt=sweep.sort_values(['screen_mm','x','y']).iloc[0]
    assert [opt.x,opt.y]==[5,3]
    np.testing.assert_allclose(sweep.to_numpy()[:,:3],source['search'],atol=5.01e-5,rtol=0)
    stats=[]
    layouts={'4':NODES[:4],'5':NODES[[0,1,2,3,8]],'8':NODES[:8],'9':NODES,
             'shift':np.vstack([NODES[:8],[opt.x,opt.y,2.9]])}
    maps={}
    for label,stations in layouts.items():
        ref=next(x for x in source['layouts'] if x['id']==label)
        cam,rangeinfo=information(p,stations)
        vis=~occulted(p[:,None],stations)
        lit=(cam*vis[...,None,None]).sum(1)
        mirror=stations.copy()
        mirror[:,1]=10-mirror[:,1]
        mvis=~occulted(p[:,None],mirror)
        minfo=information(p,mirror)[0]
        tests={'open':sensitivity(cam.sum(1)),'screen':sensitivity(lit[keep]),
            'range':sensitivity(rangeinfo.sum(1)),
            'equal':sensitivity(lit[keep]*4/vis[keep].sum(1)[:,None,None]),
            'mirror':sensitivity((minfo*mvis[...,None,None]).sum(1)[keep]),
            'best4':four(cam[common],vis[common])[0]}
        for k,v in tests.items():
            ok=np.isfinite(v)
            results=[int(ok.sum()),int((~ok).sum()),*np.percentile(v[ok],[50,95,100])]
            val=ref['summary'][k]
            np.testing.assert_allclose(results,[val[key] for key in ['count','invalid','p50','p95','max']],rtol=0,atol=5.01e-5)
            stats.append([label,k,*results,'dimensionless' if k=='range' else 'mm'])
        c,r=information(s,stations)
        v=~occulted(s[:,None],stations)
        for key,info in [('open',c.sum(1)),('screen',(c*v[...,None,None]).sum(1)),('range',r.sum(1))]:
            arr=sensitivity(info).reshape(3,40,40)
            coded=np.rint(arr*(100 if key=='range' else 10))
            if key=='screen':
                arr[~outside.reshape(arr.shape)]=np.nan
                coded[~outside.reshape(arr.shape)]=-1
            np.testing.assert_array_equal(coded.reshape(3,-1),ref['maps'][key])
            maps[label+'_'+key]=arr
    table=pd.DataFrame(stats,columns='layout condition count invalid p50 p95 maximum unit'.split())
    table.to_csv(out/'bounds.csv',index=False)
    np.savez_compressed(out/'grid.npz',x=AX,y=AX[::-1],z=PLANES,visible=visible.reshape(3,40,40,9),
                        outside=outside.reshape(3,40,40),**maps)
    print(table.pivot(index='layout',columns='condition',values='p95').round(4))
    print('Minimax over two screens',sweep.nsmallest(1,'worst_mm'))
    return table

def bearings():
    out=folder('geometry')
    rng=np.random.default_rng(11623)
    axis=np.arange(.625,10,1.25)
    one=np.array(list(itertools.product(axis,axis,PLANES)))
    truth=np.tile(one,(32,1))
    prior=truth+.05*rng.standard_normal(truth.shape)
    u=unit(truth[:,None]-NODES)
    # Use the vector triple product to draw tangent noise.
    z=rng.standard_normal(u.shape)
    direction=unit(u+.001*np.cross(u,np.cross(z,u)))
    prior_info,_=information(prior)
    _,ids=four(prior_info)
    choose=np.zeros(direction.shape[:-1],bool)
    np.put_along_axis(choose,ids,True,axis=1)
    # Solve the stacked weighted cross-product equations by SVD.
    # pinv is only used for full-column-rank designs, checked separately.
    weights=1/norm(prior[:,None]-NODES)
    cross=skew(direction)*weights[...,None,None]
    all_on=np.ones_like(choose)
    shifted=NODES.copy()
    shifted[-1,0]+=.03
    # Single installed four-camera layout trained on the lower half of the X grid.
    train=one[:,0]<5
    expected,_=information(one[train])
    chosen=min(itertools.combinations(range(9),4),key=lambda group:np.percentile(sensitivity(expected[:,group].sum(1)),95))
    fit_set={}
    stat=[]
    ref=get(REPO/'docs/rays.json')
    err={}
    for key,mask,origins in [('top',np.arange(9)<4,NODES),('pick',choose,NODES),('all',all_on,NODES),
               ('n9',all_on,shifted),('common',all_on,NODES+[.03,0,0]),
               ('trained',np.isin(np.arange(9),chosen),NODES)]:
        design=cross*mask[...,None,None]
        rhs=mv(design,origins).reshape(len(one)*32,27)
        design=design.reshape(-1,27,3)
        assert (np.linalg.matrix_rank(design)==3).all()
        sol=mv(np.linalg.pinv(design),rhs)
        fit_set[key]=sol
        residual=mv(design,sol)-rhs
        if key=='all':res0=residual
        if key=='common':
            assert np.max(np.abs(residual-res0))<1e-10
            assert np.max(np.abs(sol-fit_set['all']-[.03,0,0]))<1e-10
        dif=(sol-truth)*1000
        error=norm(dif).reshape(32,-1)
        err[key]=error
        fields=dict(median=np.median(error),p95=np.percentile(error,95),peak=error.max(),
                     rms=np.sqrt((error**2).mean()),over=int((error>20).sum()),bias=dif.mean(0),
                     trial_p95=np.percentile(error,95,axis=1))
        if key in ref['rows']:
            for k,val in fields.items():np.testing.assert_allclose(val,ref['rows'][key][k],atol=1e-7,rtol=0)
        stat.append([key,*[fields[k] for k in ['median','p95','peak','rms','over']],*fields['bias'],
                    np.percentile(error[:,train],95),np.percentile(error[:,~train],95)])
    table=pd.DataFrame(stat,columns='strategy median_mm p95_mm peak_mm rms_mm breaches bias_x_mm bias_y_mm bias_z_mm x_train_p95_mm x_holdout_p95_mm'.split())
    table.to_csv(out/'rays.csv',index=False)
    deltas=np.percentile(err['pick'],95,axis=1)-np.percentile(err['top'],95,axis=1)
    draws=rng.choice(deltas,(20000,32),replace=True)
    ci=np.percentile(np.median(draws,axis=1),[2.5,97.5])
    np.testing.assert_allclose(ci,ref['ci95'],rtol=0,atol=1e-7)
    summary=dict(median_paired_p95_change_mm=np.median(deltas),ci95_mm=ci,wins=int((deltas<0).sum()),trained_nodes=(np.array(chosen)+1),
        training_rule='Minimize spatial P95 of local bounds at open x < 5 only',test='x >= 5')
    dump(out/'matched.json',summary)
    pd.DataFrame({key:np.percentile(arr,95,axis=1) for key,arr in err.items()}).rename_axis('draw').to_csv(out/'by_draw_p95_mm.csv')
    np.savez_compressed(out/'rays.npz',truth_m=truth,prior_m=prior,bearing=direction,selected_nodes=ids+1,**fit_set)
    print(table.to_string(index=False))
    print(summary)
    return table

def rank_checks():
    out=folder('geometry')
    p=np.array([5.,4.,1.5])
    arms=np.array([[.02,.08,.01],[-.02,-.04,.01],[.008,-.117,-.02]])
    tag=unit(p+TAG-NODES)
    mats={
        'one direction':skew(unit(p-NODES[0])),
        'top ranges on plane':unit(np.array([5,4,2.75])-NODES[:4]),
        'all ranges on upper plane':unit(np.array([5,4,2.75])-NODES),
        'single tag, nine ranges':np.column_stack([tag,-tag@skew(TAG)]),
        **{f'{n} identified 3D points':np.vstack([np.column_stack([I,-skew(arm)]) for arm in arms[:n]]) for n in (1,2,3)}
    }
    ranks=[np.linalg.matrix_rank(m) for m in mats.values()]
    assert ranks==[2,2,3,3,3,5,6]
    # Mirrored solutions inside the assumed room, no noise or singular derivative required.
    a,b=[np.array([4.,4.,z]) for z in (2.55,2.95)]
    np.testing.assert_allclose(norm(a-NODES[:4]),norm(b-NODES[:4]),atol=1e-12)
    assert np.linalg.matrix_rank(unit(a-NODES[:4]))==3
    # Fix the antenna, change yaw. Ranges agree exactly although the tip moves.
    rad=np.deg2rad(10)
    R=np.array([[np.cos(rad),-np.sin(rad),0],[np.sin(rad),np.cos(rad),0],[0,0,1]])
    p2=p+TAG-R@TAG
    pt1=p+TIP
    pt2=p2+R@TIP
    np.testing.assert_allclose(norm(p2+R@TAG-NODES),norm(p+TAG-NODES),atol=1e-13)
    assert norm(pt1-pt2)>.02
    dump(out/'observability.json',{'instantaneous':{k:dict(rank=int(r),cols=m.shape[1],sv=np.linalg.svdvals(m)) for (k,m),r in zip(mats.items(),ranks)},
        'mirror_xyz_m':[a,b],'mirror_range_m':norm(a-NODES[:4]),'fixed_tag_m':p+TAG,'yaw_deg':10,'tips_m':[pt1,pt2],'separation_mm':1000*norm(pt1-pt2)})
    print('Tip separation at fixed tag in mm',1000*norm(pt1-pt2))
if __name__=='__main__':
    rank_checks()
    survey()
    bearings()
