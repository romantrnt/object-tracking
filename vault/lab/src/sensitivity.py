"""Finite-window, range-only sensitivity of the right-error inertial model during optical loss.
No process noises or priors are appended. A column scale changes numerical conditioning by design.
"""
import numpy as np,pandas as pd
from scipy.spatial.transform import Rotation as Rot
from common import *
from sqrt_filter import linearize,DT
SCALE=np.repeat([.020,.020,np.deg2rad(1),.02,.003,.005],3)
MOTION=('still','cruise','surge','turn','rich')
PLANS=('center','single','free_arm','baseline','triangle','single_quiet','single_sparse')
SIG=.060

def args(motion,seconds):
    t=np.arange(round(seconds/DT))*DT
    a=np.zeros((len(t),3));w=np.zeros_like(a)
    p0=np.array([4.,5.,1.5])
    v0=np.array([0. if motion=='still' else .32,0.,0.])
    if motion in ('surge','rich'):a[:,0]=1.25*np.cos(2*np.pi*t/1.2)
    if motion in ('turn','rich'):w[:,2]=1.15*np.cos(2*np.pi*t/1.6)
    if motion=='rich':
        w[:,0]=.93*np.cos(2*np.pi*t/1.1)
        w[:,1]=1.42*np.cos(2*np.pi*t/1.9)
        a[:,1]=1.5*np.cos(2*np.pi*t/1.7)
        a[:,2]=1.65*np.cos(2*np.pi*t/.96)
    r=Rot.identity()
    f=np.zeros_like(a)
    for i in range(len(t)):
        f[i]=r.inv().apply(a[i]-G)
        r=r*Rot.from_rotvec(w[i]*DT)
    return p0,v0,f,w

def plan(name):
    levers=[TAG]
    if name=='center':levers=[np.zeros(3)]
    if name in ('baseline','triangle'):levers.append(-TAG)
    if name=='triangle':levers.append(np.array([.022,0.,0.]))
    return np.stack(levers),(.006 if name=='single_quiet' else SIG),(25 if name=='single_sparse' else 5),(18 if name=='free_arm' else 15)

def rows(name,inputs):
    arms,sd,di,d=plan(name)
    p,v,f,w=inputs
    R=np.eye(3)
    F0=np.eye(15)
    A=[];truth=[]
    for i in range(len(f)+1):
        if i%di==0:
            # Equal number of scalar ranges. Rotate assignment, including the last partial cycle.
            j=(i//di+np.arange(len(NODES)))%len(arms)
            L=arms[j]
            delta=p+L@R.T-NODES
            U=unit(delta)
            B=np.zeros((9,d))
            B[:,:3]=U
            B[:,6:9]=np.einsum('ni,nij->nj',U,-R@skew(L))
            B[:,:15]=B[:,:15]@F0
            if d==18:B[:,15:]=U@R
            A.append(B*SCALE[:d]/sd)
            truth.append(np.r_[i*DT,p,v,R.ravel()])
        if i==len(f):break
        a=G+R@f[i]
        p=p+v*DT+.5*a*DT**2
        v=v+a*DT
        dr,F,_=linearize(R[None],f[i:i+1],w[i:i+1])
        F0=F[0]@F0
        R=R@dr[0]
    return np.vstack(A),np.stack(truth)

def numerical(name,inputs,step=.0001):
    """Perturb all initial-state columns together in a batch. Use SciPy rotations instead of estimator algebra."""
    arms,sd,di,d=plan(name)
    p0,v0,f,w=inputs
    eps=np.vstack([np.diag(SCALE[:d]),-np.diag(SCALE[:d])])*step
    p,v=p0+eps[:,:3],v0+eps[:,3:6]
    r=Rot.from_rotvec(eps[:,6:9])
    out=[]
    for i in range(len(f)+1):
        if i%di==0:
            j=(i//di+np.arange(9))%len(arms)
            L=arms[None,j]+(eps[:,None,15:] if d==18 else 0.)
            s=p[:,None]+L@tr(r.as_matrix())
            z=norm(s-NODES)
            out.append((z[:d]-z[d:]).T/(2*step*sd))
        if i==len(f):break
        a=G+r.apply(f[i]-eps[:,9:12])
        p=p+DT*v+.5*DT**2*a
        v=v+a*DT
        r=r*Rot.from_rotvec(DT*(w[i]-eps[:,12:15]))
    return np.vstack(out)

def conditional(A,j):
    B=np.delete(A,j,axis=1)
    return norm(A[:,j]-B@np.linalg.lstsq(B,A[:,j],rcond=1e-8)[0])

def run():
    dest=folder('ambiguity')
    ledger=[];saved={}
    for seconds in [.5,2.,4.]:
        for kind in MOTION:
            inputs=args(kind,seconds)
            for plan_name in PLANS:
                A,truth=rows(plan_name,inputs)
                tag=kind+'_'+plan_name+'_'+str(int(seconds*1000))
                assert np.all(truth[:,1:4]>0) and np.all(truth[:,1:4]<[10,10,3])
                _,s,vt=np.linalg.svd(A,full_matrices=False)
                d=A.shape[1];r=int((s>s[0]*1e-8).sum())
                row=dict(motion=kind,plan=plan_name,seconds=seconds,rows=len(A),states=d,rank=r,
                    rank_1e6=int((s>s[0]*1e-6).sum()),rank_1e10=int((s>s[0]*1e-10).sum()),above_noise=int((s>=1).sum()),
                    largest=s[0],smallest=s[-1],condition=(s[0]/s[-1] if r==d else None),
                    conditional_yaw=conditional(A,8),conditional_bg_z=conditional(A,14))
                if seconds==2 and plan_name in ['single','free_arm','triangle']:
                    err=abs(numerical(plan_name,inputs)-A).max()
                    assert err<3e-6,err
                    row['jacobian_check']=err
                saved[tag+'_s']=s;saved[tag+'_Vt']=vt
                if seconds==2:
                    saved[tag+'_A']=A
                    if plan_name=='single':
                        saved[kind+'_truth']=truth
                        saved[kind+'_specific']=inputs[2]
                        saved[kind+'_omega']=inputs[3]
                ledger.append(row)
    df=pd.DataFrame(ledger)
    df.to_csv(dest/'window.csv',index=False)
    np.savez_compressed(dest/'window.npz',**saved)
    dump(dest/'assumptions.json',dict(dt=DT,gravity=G,anchors=NODES,columns='dp,dv,dtheta_local,dba,dbg[,dtag_body] in groups of three',
        scale_si=SCALE,threshold='rank relative 1e-8, singular value >=1 for unit whitened signal',
        plans={s:dict(levers_m=plan(s)[0],std_m=plan(s)[1],sample_ticks=plan(s)[2]) for s in PLANS},
        design='Uncorrelated range noise, fixed inputs, no bias evolution, no prior or optical rows. Equal 9 ranges per epoch.'))
    print(df.query('seconds==2').pivot(index='motion',columns='plan',values='rank').to_string())
    print(df.query('seconds==2').pivot(index='motion',columns='plan',values='above_noise').to_string())
    print(df.query('seconds==2 and plan=="single"').round(7).to_string(index=False))
    print('Maximum scaled central difference error',df.jacobian_check.max())
if __name__=='__main__':run()
