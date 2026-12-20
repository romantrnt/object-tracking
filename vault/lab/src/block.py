"""A second moving frame. The principal design is the original delayed room filter.
Compare incremental information at a common 25 Hz correction budget on paired sensor logs.
All precision and lag choices are explicit synthetic interventions, not sensor specifications.
"""
from dataclasses import dataclass,asdict
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from common import RUN,folder,dump,hit,mv,tr,norm,TIP,skew
from synthetic import create
from navigation import packets,replay,standard
import sqrt_filter as sf

N=64
START,END=150,350
K=np.arange(START,END,4)
DEG=np.pi/180
NOISE=192745
PREFIX=6319

@dataclass(frozen=True)
class Scenario:
    key:str
    use:str='rotation'
    rel_deg:float=.5
    frame_deg:float=.18
    frame_mm:float=4.
    rel_mm:float=5.
    slip_deg:float=0.
    clock_ms:int=0
    offset_mm:float=0.
    gap:str='open'
    bias:float=0.
    lag:int=2

CASES=[
    Scenario('room','none'),
    Scenario('direct_axis','direct_rotation'),
    Scenario('direct_pose','direct_full'),
    Scenario('registered_axis'),
    Scenario('registered_pose','full'),
    Scenario('position_only','position'),
    Scenario('pose_no_cross','separate'),
    Scenario('axis_010',rel_deg=.1),
    Scenario('axis_025',rel_deg=.25),
    Scenario('axis_100',rel_deg=1),
    Scenario('axis_200',rel_deg=2),
    Scenario('axis_weak_frame',frame_deg=1),
    Scenario('axis_slip',slip_deg=.5),
    Scenario('pose_slip','full',slip_deg=.5),
    Scenario('pose_shift','full',offset_mm=30),
    Scenario('axis_skew',clock_ms=-10),
    Scenario('pose_skew','full',clock_ms=-10),
    Scenario('pose_half','full',gap='second_hidden'),
    Scenario('pose_common','full',gap='both_hidden'),
    Scenario('axis_half',gap='second_hidden'),
    Scenario('pose_60ms','full',lag=6),
    Scenario('rf_stress','none',bias=.45),
    Scenario('axis_stress',bias=.45),
    Scenario('pose_stress','full',bias=.45),
]

def frames(q):
    t=np.arange(len(q.p))*.01
    p=np.c_[4.8+.385*np.sin(2*t-.2),4.665-.095*np.cos(1.8*t),1.35+.035*np.sin(2*t)]
    r=Rotation.from_euler('ZXY',np.c_[.29*np.sin(3.4*t+.2),.047*np.sin(2*t),.08*np.cos(2.7*t)]).as_matrix()
    h=mv(tr(r),q.p-p)
    a=tr(r)@q.r
    np.testing.assert_allclose(p+mv(r,h),q.p,rtol=0,atol=1e-13)
    np.testing.assert_allclose(r@a,q.r,rtol=0,atol=1e-13)
    assert norm(h).min()>.36 and norm(h).max()<.61
    return p,r,h,a

def jacobian(b,h,a):
    # Rows are dp_W and local right rotation at H. Columns are
    # W position of B, right B angle, H position in B axes and right H angle.
    J=np.zeros(b.shape[:-2]+(6,12))
    J[...,:3,:3]=np.eye(3)
    J[...,:3,3:6]=-b@skew(h)
    J[...,:3,6:9]=b
    J[...,3:,3:6]=tr(a)
    J[...,3:,9:]=np.eye(3)
    return J

def check_frames(q,frame):
    p,r,h,a=[w[K] for w in frame]
    J=jacobian(r,h,a)
    def residual(x):
        rb=r@Rotation.from_rotvec(x[3:6]).as_matrix()
        ra=a@Rotation.from_rotvec(x[9:12]).as_matrix()
        return np.c_[p+x[:3]+mv(rb,h+x[6:9])-q.p[K],
            Rotation.from_matrix(tr(q.r[K])@rb@ra).as_rotvec()]
    num=np.stack([(residual(x)-residual(-x))/(2e-6) for x in 1e-6*np.eye(12)],axis=-1)
    np.testing.assert_allclose(J,num,atol=1e-8,rtol=0)
    # Same relative history for motion with a constant world yaw about [5,5,0] and translation.
    R=Rotation.from_euler('z',1.,degrees=True).as_matrix()
    shift=np.array([5,5,0])-R@[5,5,0]+[.1,0,0]
    ph,rh=mv(R,q.p[K])+shift,R@q.r[K]
    pp,rr=mv(R,p)+shift,R@r
    np.testing.assert_allclose(mv(tr(rr),ph-pp),h,atol=1e-12,rtol=0)
    np.testing.assert_allclose(tr(rr)@rh,a,atol=1e-12,rtol=0)
    gap=1000*norm(hit(ph+rh@TIP,rh[...,1])-hit(q.p[K]+q.r[K]@TIP,q.r[K,...,1]))
    assert np.isfinite(gap).all()
    return dict(max_J_error=abs(J-num).max(),reach_m=[norm(h).min(),norm(h).max()],
        local_gauge=dict(yaw_deg=1,shift_mm=100,wall_gap_mm=[gap.min(),gap.max()],
        conditions='The local transform sequence is unchanged. No absolute ranges or optical priors in this gauge test.'))

def compose(c,q,frame,raw):
    p,r,h,a=frame
    sigma=np.repeat([c.frame_mm/1000,c.frame_deg*DEG,c.rel_mm/1000,c.rel_deg*DEG],3)
    xi=raw*sigma
    assert c.clock_ms%10==0
    s=K+c.clock_ms//10
    bpos=p[s,None]+xi[...,:3]+[c.offset_mm/1000,0,0]
    b=r[s,None]@sf.rot_jac(xi[...,3:6])[0]@Rotation.from_euler('z',c.slip_deg,degrees=True).as_matrix()
    local=h[K,None]+xi[...,6:9]
    link=a[K,None]@sf.rot_jac(xi[...,9:12])[0]
    factor=jacobian(b,local,link)*sigma
    C=factor@tr(factor)
    pos=bpos+mv(b,local)
    rot=b@link
    if c.use.startswith('direct'):
        pos=q.p[K,None]+xi[...,:3]
        rot=q.r[K,None]@sf.rot_jac(xi[...,3:6])[0]
        C=np.broadcast_to(np.diag(sigma[:6]**2),C.shape)
    elif c.use=='separate':
        C[...,:3,3:]=0
        C[...,3:,:3]=0
    keep=(K<250 if c.gap=='second_hidden' else np.repeat(c.gap!='both_hidden' and c.use!='none',len(K)))
    which='rotation' if 'rotation' in c.use else 'position' if c.use=='position' else 'full'
    sl={'rotation':slice(3,6),'position':slice(0,3),'full':slice(0,6)}[which]
    lower=np.linalg.cholesky(C[...,sl,sl])
    messages=[(t+c.lag,t,t,'w',(which,pos[j],rot[j],lower[j])) for j,t in enumerate(K) if keep[j]]
    return messages,dict(tick=K,frame_tick=s,used=keep,block_p=bpos,block_r=b,local_p=local,local_r=link,
        observed_p=pos,observed_r=rot,R=C,noise_sd=sigma)

def errors(q,z,history):
    p,v,r,ba,bg=[np.stack([x[i] for x in history]) for i in range(5)]
    ids=np.arange(1,len(p)+1)
    direct=q.r[ids,None,...,1]
    pred=r[...,1]
    theta=np.arctan2(norm(np.cross(direct,pred)),(direct*pred).sum(-1))/DEG
    da=sf.log3(tr(r)@q.r[ids,None])
    true=q.p[ids]+q.r[ids]@TIP
    tip=p+r@TIP
    wall=hit(tip,pred)
    ref=hit(true,direct[:,0])
    assert np.isfinite(ref).all()
    # An angular rate corrected by the last available bias at each emission. The raw gyro
    # corresponds to the previous interval. Its white noise is not an attitude error.
    true_w=sf.log3(tr(q.r[ids-1])@q.r[ids])/.01
    rate=norm(z.imu[...,3:]-bg-true_w[:,None])/DEG
    gyro_bias=norm(bg-q.bg[ids])/DEG
    e=dict(centre_mm=1000*norm(p-q.p[ids,None]),tip_mm=1000*norm(tip-true[:,None]),
        angle_deg=norm(da)/DEG,direction_deg=theta,wall_mm=1000*norm(wall-ref[:,None]),
        bias_dps=gyro_bias,rate_dps=rate)
    state=dict(p=p[:,0],r=r[:,0],tip=tip[:,0],wall=wall[:,0],true_wall=ref,gyro_bias=bg[:,0])
    return e,state

def assess(c,q,z,fr,noise):
    cfg=standard('chain','gate' if c.bias else 'ranges')
    aids,obs=compose(c,q,fr,noise)
    messages=packets(z,cfg)+aids
    history,mask,_,_,steps,_=replay(z,cfg,incoming=messages)
    data,state=errors(q,z,history)
    t=END-1
    w=slice(START-1,END-1)
    nees=sf.nees(history[t-1],q.p[t],q.v[t],q.r[t],q.ba[t],q.bg[t])
    vals={k:v[w] for k,v in data.items()}
    invalid=(~np.isfinite(vals['wall_mm'])).sum(axis=0)
    trials=dict(case=c.key,draw=np.arange(N),aids=len(aids),end_nees=nees,invalid=invalid,
        replay_steps=steps[w].sum(),end_bias_dps=vals['bias_dps'][-1],rate_rms_dps=np.mean(vals['rate_dps']**2,axis=0)**.5)
    for k,v in vals.items():
        if k.startswith(('bias','rate')):continue
        trials['peak_'+k]=np.max(v,axis=0)
    for k,limit in [('centre_mm',20),('tip_mm',20),('wall_mm',50)]:
        trials['pass_'+k]=(vals[k]<=limit).all(axis=0).astype(int)
        trials['ticks_'+k]=(vals[k]<=limit).sum(axis=0)
    assert np.isfinite(nees).all()
    end=dict(index_ms=np.arange(1,len(history)+1)*10,mask=mask,replay_steps=steps,
        **state,**{k:a[:,0] for k,a in data.items()})
    line=pd.DataFrame(end['index_ms'],columns=['time_ms'])
    line['case']=c.key
    line['mask']=mask
    for k,x in data.items():
        line['p50_'+k]=np.nanmedian(x,axis=1)
        line['p95_'+k]=np.nanpercentile(x,95,axis=1)
    return pd.DataFrame(trials),line,vals,obs,end

def run():
    out=folder('block')
    q,z=create('chain',N,PREFIX)
    fr=frames(q)
    info=check_frames(q,fr)
    print(info,flush=True)
    noise=np.random.default_rng(NOISE).normal(size=(len(K),N,12))
    np.savez_compressed(out/'sensors.npz',**vars(z),block_noise=noise)
    np.savez_compressed(out/'truth.npz',**vars(q),block_p=fr[0],block_r=fr[1],local_p=fr[2],local_r=fr[3])
    frames_out=[];lines=[];archive={};states={};summary=[]
    for c in CASES:
        t,line,vals,obs,s=assess(c,q,z,fr,noise)
        if c.key in ('registered_pose','pose_skew'):np.savez_compressed(out/(c.key+'-log.npz'),**obs)
        frames_out.append(t);lines.append(line)
        for k,v in vals.items():archive[c.key+'_'+k]=v
        for k,v in s.items():states[c.key+'_'+k]=v
        if c.key in ('room','rf_stress'):
            prev=pd.read_csv(RUN/'chain'/'draws.csv')
            expected=prev[prev['mode']==('ranges' if c.key=='room' else 'gate')]
            for col in ('tip_mm','wall_mm','angle_deg'):
                np.testing.assert_allclose(t['peak_'+col].values[:32],expected[col].values,rtol=0,atol=1e-8)
        if c.key=='pose_common':
            for k,v in vals.items():np.testing.assert_array_equal(v,archive['room_'+k])
        row={k:t[k].median() for k in t if k.startswith(('peak','end_bias','rate_'))}
        for k in t:
            if k.startswith(('ticks','pass','invalid')):row[k]=int(t[k].sum())
        row.update(case=c.key,aids=int(t.aids.iloc[0]),replay_steps=int(t.replay_steps.iloc[0]),mean_nees=t.end_nees.mean())
        summary.append(row)
        print(c.key,'axis wall tip bias',*[round(row[k],5) for k in ['peak_direction_deg','peak_wall_mm','peak_tip_mm','end_bias_dps']],row['invalid'],flush=True)
    pd.DataFrame(summary).set_index('case').to_csv(out/'summary.csv')
    trials=pd.concat(frames_out,ignore_index=True)
    trials.to_csv(out/'trials.csv',index=False)
    pd.concat(lines).to_csv(out/'timeline.csv',index=False)
    np.savez_compressed(out/'errors.npz',**archive)
    np.savez_compressed(out/'first.npz',**states)
    rng=np.random.default_rng(192746)
    ix=rng.integers(0,N,size=(20000,N))
    pairs=[]
    for c in CASES[1:]:
        a=trials[trials.case==c.key].reset_index(drop=True)
        b=trials[trials.case==('rf_stress' if c.bias else 'room')].reset_index(drop=True)
        for k in ('peak_direction_deg','peak_angle_deg','peak_centre_mm','peak_tip_mm','peak_wall_mm','end_bias_dps','rate_rms_dps'):
            d=(a[k]-b[k]).values
            valid=np.isfinite(d)
            assert valid.all()
            lo,hi=np.quantile(np.median(d[ix],axis=1),[.025,.975])
            pairs.append(dict(case=c.key,control=b.case[0],metric=k,median_delta=np.median(d),lo=lo,hi=hi,wins=int((d<0).sum())))
    pd.DataFrame(pairs).to_csv(out/'contrasts.csv',index=False)
    dump(out/'design.json',dict(**info,scenarios=[asdict(c) for c in CASES],seeds=[PREFIX,NOISE,192746],
        observations='Synchronized room pose of B and relative pose H in B, independent isotropic Gaussian capture errors. Recompose on SE(3). Propagate right angular and additive position uncertainty with the joint Jacobian.',
        limits='One path. SD per axis. Delay in 10 ms ticks, sample gap [1.50,3.50) s. Relative capture occurs at tick K. clock_ms changes physical B epoch without updating the metadata used by the filter. Slip is constant local B yaw. UWB stress adds 0.45 m on N1 and N5 with sequential 3 sigma gate.',
        inputs='sensors.npz includes paired draws before masking. Gyro and accelerometer samples start on the interval ending at 10 ms. Block noise 50 x 64 x 12 in [pWB,angleWB,pBH,angleBH]. truth.npz uses time from 0. First 32 original chain draws are checked.',
        clock='100 Hz emission. first.npz time 10 to 4200 ms, mask 1 IR, 2 LH, 4 ranges, 8 optional correction. errors.npz spans 200 requested ticks x 64 draws. Zero-order last gyro corrected with latest estimated bias. End NEES at 3490 ms.',
        paired='20,000 paired resamples of 64 noise sequences. Difference of each pair before computing the median. No intervals over room positions, operators or devices.'))
if __name__=='__main__':run()
