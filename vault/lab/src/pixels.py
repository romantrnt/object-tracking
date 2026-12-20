"""Direct rigid reprojection, and a separate stress test of identity recovery."""
import itertools,math
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,folder,dump,norm,tr,mv,TIP,hit,skew
from camera import Camera,fixtures,triangulate,rigid,cv

def lens_models():
    cal=np.load(RUN/'camera/calibration.npz')
    return [Camera(cal['K'],cal['D'],c,a) for c,a in zip(cal['C'],cal['a_m'])]

def model(p,r,local,cams):
    """Project all markers. The camera Jacobian comes from the translation block of OpenCV."""
    C=np.stack([cam.C for cam in cams])
    origins=np.stack([cam.a for cam in cams])
    K=cams[0].K;D=cams[0].D
    body=p[:,None]+local@tr(r)
    points=np.einsum('nmki,kji->nmkj',body[:,:,None]-origins,C)
    assert points[:,:,:,2].min()>0
    vec,J=cv.projectPoints(points.reshape(-1,3),np.zeros(3),np.zeros(3),K,D)
    uv=vec.reshape(*points.shape[:-1],2)
    jpixel=J[:,3:6].reshape(*uv.shape,3)@C
    matt=-r[:,None]@skew(local)
    return uv,np.concatenate([jpixel,jpixel@matt[:,:,None]],axis=-1)

def optimize(uv,mask,local,cams,p,r,passes=6):
    """One direct pose per frame, initialized by ray intersection. No temporal prior."""
    p=p.copy();r=r.copy()
    costs=[]
    for k in range(passes+1):
        pred,J=model(p,r,local,cams)
        residual=np.where(mask[...,None],uv-pred,0)
        costs.append(np.sqrt(np.sum(residual**2,(1,2,3))/mask.sum((1,2))))
        if k==passes:break
        A=(J*mask[...,None,None]).reshape(len(p),-1,6)
        z=residual.reshape(len(p),-1,1)
        N=tr(A)@A
        step=np.linalg.solve(N,tr(A)@z)[...,0]
        p+=step[:,:3]
        r=r@Rotation.from_rotvec(step[:,3:]).as_matrix()
    return p,r,np.stack(costs,axis=1),np.linalg.cond(N)
def check_gradient(local,cams,p,r):
    pred,J=model(p,r,local,cams)
    diff=[]
    for i,e in enumerate(np.eye(6)*1e-6):
        q=[]
        for sign in (-1.,1.):
            dr=Rotation.from_rotvec(sign*e[3:]).as_matrix()
            q.append(model(p+sign*e[:3],r@dr,local,cams)[0])
        diff.append(abs((q[1]-q[0])/(2e-6)-J[...,i]).max())
    assert max(diff)<1e-5,diff
    return diff

def direct(raw,cams,out):
    t,gp,gr,_,local,*_=fixtures()
    pix=raw['uv_px']
    poses=np.load(out/'poses.npz')
    frames=[];results=[];stored={'time_s':t}
    grad=check_gradient(local,cams,gp[::80],gr[::80])
    for case,mask in [('open',raw['inside']&(raw['emission_cosine']>.05)),('screen',raw['visible']),('grip',raw['visible']&raw['grip_free'][None,:,None])]:
        start_p=poses[case+'_p_m']
        start_r=poses[case+'_R']
        assert np.isfinite(start_r).all()
        p,r,obs,cond=optimize(pix,mask,local,cams,start_p,start_r)
        assert np.all(obs[:,-1]<=obs[:,0]+1e-8)
        stored[case+'_p_m']=p;stored[case+'_R']=r;stored[case+'_rms_px']=obs
        for method,P,R,C in [('triangulate',start_p,start_r,obs[:,0]),('pixels',p,r,obs[:,-1])]:
            tip=P+R@TIP;truth=gp+gr@TIP
            e=norm(tip-truth)*1000
            wall=norm(hit(tip,R[...,1])-hit(truth,gr[...,1]))*1000
            assert np.isfinite(wall).all()
            rot_error=Rotation.from_matrix(tr(gr)@R).as_rotvec()
            angle=np.rad2deg(norm(rot_error))
            pointing=np.rad2deg(np.arccos(np.clip((gr[...,1]*R[...,1]).sum(1),-1,1)))
            frames.append(pd.DataFrame(dict(case=case,method=method,time_s=t,tip_mm=e,wall_mm=wall,attitude_deg=angle,
                axis_deg=pointing,roll_local_deg=np.rad2deg(rot_error[:,1]),rms_px=C)))
            q=lambda x:np.percentile(x,95)
            results.append([case,method,len(t),np.median(C),q(e),e.max(),q(wall),wall.max(),q(angle),q(pointing),
                q(np.abs(np.rad2deg(rot_error[:,1]))),np.median(cond)])
    stats=pd.DataFrame(results,columns='case method n median_px tip_p95_mm tip_max_mm wall_p95_mm wall_max_mm attitude_p95_deg axis_p95_deg roll_p95_deg cond_after'.split())
    print(stats.round(4).to_string(index=False))
    stats.to_csv(out/'direct.csv',index=False)
    pd.concat(frames).to_csv(out/'direct-frames.csv',index=False)
    np.savez_compressed(out/'direct-poses.npz',**stored)
    dump(out/'direct.json',dict(scheme='6 Gauss-Newton steps in [world translation, right-local rotation] from Kabsch, using every observed label even if only one camera sees it',
        lens='OpenCV raw projection and translation partials',finite_difference_step=1e-6,max_abs_diff=grad,order='x y z rx ry rz'))

def assign(points,good,local):
    """Select a label mapping by shape alone, knowing at most one transposition."""
    candidates=[(-1,-1)]+list(itertools.combinations(range(len(local)),2))
    costs=[]
    for i,j in candidates:
        xyz=points.copy()
        if i>=0:
            allow=good[:,i]&good[:,j]
            xyz[allow,i]=points[allow,j]
            xyz[allow,j]=points[allow,i]
        assert np.isfinite(xyz[good]).all()
        _,_,rms,ok=rigid(xyz,good,local)
        if i>=0:ok&=good[:,i]&good[:,j]
        costs.append(np.where(ok,rms,np.inf))
    costs=np.stack(costs,axis=1)
    rank=np.argsort(costs,axis=1)
    label=np.array(candidates)[rank[:,0]]
    best,two=np.take_along_axis(costs,rank[:,:2],axis=1).T
    threshold=(best<.005)&(best<.6*two)
    corrected=points.copy()
    for i,(a,b) in enumerate(label):
        if a>=0:corrected[i,[a,b]]=corrected[i,[b,a]]
    p,r,_,ok=rigid(corrected,good,local)
    return p,r,threshold&ok,label,best,two,costs[:,0]

def identity(raw,cams,out):
    t,gp,gr,axis,local,*_=fixtures()
    seed=80361;frame=[]
    for draw,child in enumerate([None]+np.random.SeedSequence(seed).spawn(8)):
        rng=np.random.default_rng(child if child else 1)
        pixels=raw['uv_px'] if child is None else raw['uv_gold_px']+rng.normal(0,.18,raw['uv_px'].shape)
        xyz,valid=triangulate(pixels,raw['visible'],cams)
        for fault in (['fixed'] if child is None else ['none','one','two']):
            x=xyz.copy()
            active=np.zeros(len(t),bool)
            order=np.full((len(t),4),-1,dtype=int)
            for i in range(len(t)):
                if fault=='none':continue
                ids=np.flatnonzero(valid[i])
                if fault=='fixed':
                    if not 2<=t[i]<3:continue
                    pairs=[ids[np.argmin(axis[ids])],ids[np.argmax(axis[ids])]]
                else:
                    pairs=list(rng.choice(ids,2 if fault=='one' else 4,replace=False))
                active[i]=True
                for j in range(0,len(pairs),2):
                    a,b=sorted(pairs[j:j+2])
                    order[i,j:j+2]=[a,b]
                    x[i,[a,b]]=x[i,[b,a]]
            p,r,ok,label,best,second,base=assign(x,valid,local)
            e=1000*norm(p+r@TIP-gp-gr@TIP)
            correct=(label==order[:,:2]).all(axis=1)&(order[:,2]<0)
            frame.append(pd.DataFrame(dict(fault=fault,draw=draw,t_s=t,altered=active,admitted=ok,tip_mm=np.where(ok,e,np.nan),
                error_if_forced_mm=e,wrong_admitted=ok&~correct,over20=ok&(e>20),failed=~ok|(e>20),first_a=order[:,0]+1,
                first_b=order[:,1]+1,second_a=order[:,2]+1,second_b=order[:,3]+1,selected_a=label[:,0]+1,selected_b=label[:,1]+1,
                best_mm=1000*best,next_mm=1000*second,uncorrected_mm=1000*base)))
    d=pd.concat(frame);d.to_csv(out/'identity-frames.csv',index=False)
    summary=d.groupby('fault').agg(slots=('draw','size'),altered=('altered','sum'),admitted=('admitted','sum'),
        wrong_admitted=('wrong_admitted','sum'),over20=('over20','sum'),failed=('failed','sum'),tip_p95_mm=('tip_mm',lambda x:x.quantile(.95)))
    summary.to_csv(out/'identity.csv')
    dump(out/'identity.json',dict(seed=seed,draws=8,mask='screen',labels='1..8, 0 means no swap',fixed='Original 601 poses, t in [2,3) swaps longest visible pair',
        test='New centroid noise. At each tick independently swap zero, one or two disjoint pairs, uniform among triangulated LEDs.',
        rule='Identity or one swap. RMS strictly <5 mm and <0.6 times runner up. No truth or prior in search.'))
    print(summary.round(4).to_string())
if __name__=='__main__':
    out=folder('camera')
    obs=np.load(out/'centroids.npz')
    cams=lens_models()
    direct(obs,cams,out);identity(obs,cams,out)
