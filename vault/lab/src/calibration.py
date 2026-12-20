"""Calibration designs with separate fit and evaluation sets. All values synthetic."""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from common import RUN,NODES,G,folder,norm,dump
SEED=203946
def clocks(rng,out):
    # 180 s session. First 120 s fits, last 60 s unseen. Quantized device ticks.
    t=np.arange(18001)*.01
    ppm=75
    td=np.round((.012+t*(1+ppm*1e-6)+rng.normal(0,30e-6,len(t)))/1e-5)*1e-5
    delayed=t+.008+rng.gamma(2,.0015,size=len(t))+.018*(rng.random(len(t))<.035)
    assert np.all(delayed>=t)
    real_pulse=t+rng.normal(0,40e-6,len(t))
    sync=np.arange(len(t))%500==0
    train=sync&(t<=120);test=t>120
    change=td+np.maximum(t-120,0.)*90e-6
    def fit(x,y):return np.polyfit(x,y,1)
    coef=fit(td[train],real_pulse[train])
    receipt=fit(td[train],delayed[train])
    offset=np.mean(real_pulse[train]-td[train])
    pred={'raw':td,'offset':td+offset,'receipt':np.polyval(receipt,td),'pulse':np.polyval(coef,td),
            'drift_change':np.polyval(coef,change),'recent':np.full(len(t),np.nan)}
    # Use only already observed synchronization pulses, never the pulse at the target timestamp.
    for now in range(500*8,len(t),500):
        ix=np.flatnonzero(sync&(np.arange(len(t))<now))[-8:]
        pred['recent'][now:now+500]=np.polyval(fit(change[ix],real_pulse[ix]),change[now:now+500])
    rows=[]
    for name,stamp in pred.items():
        e=(stamp[test]-t[test])*1000
        assert np.isfinite(e).all()
        rows.append([name,np.mean(e),np.percentile(abs(e),95),np.max(abs(e)),np.percentile(abs(e),95)*1.2,np.percentile(abs(e),95)*4.5])
    frame=pd.DataFrame(dict(truth_s=t,device_s=td,changed_device_s=change,arrival_s=delayed,train=train,
        reference_pulse_s=np.where(sync,real_pulse,np.nan),**{k+'_s':v for k,v in pred.items()}))
    frame.to_csv(out/'clock.csv',index=False,float_format='%.10f')
    report=pd.DataFrame(rows,columns='model mean_ms abs_p95_ms abs_peak_ms at_1p2_mps_mm at_4p5_mps_mm'.split())
    report.to_csv(out/'clock-summary.csv',index=False)
    print(report.round(5).to_string(index=False))
    return dict(ppm=ppm,offset_s=.012,device_sd_s=30e-6,quantization_s=1e-5,reference_pulse_sd_s=40e-6,interval_s=5,
        fit_through_s=120,test_samples=int(test.sum()),affine=coef,arrival_fit=receipt,offset_fit=offset,additional_ppm_after_fit=90,
        delay='8 ms plus Gamma(k=2, scale=1.5 ms) plus 18 ms on 3.5% of events. The recent fit uses eight past pulses, refreshing every five seconds.')

def inertial(rng,out):
    d=pd.read_csv(RUN/'mujoco/cradle.csv').iloc[::10]
    results=[];raw={};spec={}
    for name,key,ref,sd,offset,mat in [
      ('accel','specific_force',9.80665,.020,[.037,-.061,.082],[[1.008,-.003,.006],[.003,.994,-.003],[-.003,.006,1.003]]),
      ('gyro','angular_rate',2.,.0015,[.0012,-.004,.003],[[1.003,-.004,.002],[.005,.995,-.004],[.001,.003,1.002]])]:
        M=np.array(mat);b=np.array(offset)
        nominal=np.vstack([np.eye(3),-np.eye(3)])*ref
        targets=np.repeat(nominal,150,axis=0)
        ev=d[[key+'_'+c for c in 'xyz']].to_numpy()
        def contaminate(z):return z@M.T+b+rng.normal(0,sd,z.shape)
        meas=contaminate(targets)
        X=np.column_stack([np.ones(len(targets)),targets])
        fit,_,rank,_=np.linalg.lstsq(X,meas,rcond=None)
        assert rank==4
        observed=contaminate(ev)
        only_bias=observed-fit[0]
        corrected=np.linalg.solve(fit[1:].T,only_bias.T).T
        for flag,val in [('raw',observed),('bias',only_bias),('affine',corrected)]:
            e=norm(ev-val)
            results.append([name,flag,np.sqrt(np.mean(e*e)),np.percentile(e,95),e.max()])
        for label,value in [('targets',targets),('measured',meas),('test_truth',ev),('test',observed),('corrected',corrected)]:
            raw[name+'_'+label]=value
        spec[name]=dict(units='m/s²' if name=='accel' else 'rad/s',positive_and_negative_level=ref,sample_count_per_axis=150,
            matrix=M,bias=b,sd=sd,fit_matrix=fit[1:].T,fit_bias=fit[0])
    np.savez_compressed(out/'axes.npz',**raw)
    tab=pd.DataFrame(results,columns='sensor correction rms p95 maximum'.split())
    tab.to_csv(out/'axes.csv',index=False);print(tab.round(6).to_string(index=False))
    return spec
def radio(rng,out):
    # Nine static offsets and uncertain anchor positions. Treat survey controls as exact in the optimizer.
    true=NODES+rng.normal(0,.018,NODES.shape)
    offsets=np.array([.065,-.035,.020,.040,.092,-.041,.016,-.012,.050])
    tags=rng.uniform([.5,.5,.35],[9.5,9.5,2.65],size=(300,3))
    survey=tags+rng.normal(0,.0005,tags.shape)
    split=180
    geometric=norm(tags[:,None]-true)
    white=rng.normal(0,.03,geometric.shape)
    los=geometric+offsets+white
    nlos=(rng.random(los.shape)<.12)&(np.arange(len(tags))[:,None]<split)
    dirty=los+.25*nlos
    def fit(samples,loss):
        result=[]
        for j,site in enumerate(NODES):
            def residual(w):return norm(survey[:split]-w[:3])+w[3]-samples[:split,j]
            fit=least_squares(residual,[*site,0.],loss=loss,f_scale=.045)
            assert fit.success
            result.append(fit.x)
        rows=np.array(result)
        return rows[:,:3],rows[:,3]
    base=np.mean(dirty[:split]-norm(survey[:split,None]-NODES),axis=0)
    choices={'nominal':(NODES,np.zeros(9)),'offset_only':(NODES,base),'clean_ls':fit(los,'linear'),
        'contaminated_ls':fit(dirty,'linear'),'soft_l1':fit(dirty,'soft_l1')}
    np.savez_compressed(out/'radio.npz',survey_m=survey,tag_true_m=tags,nodes_true_m=true,offset_true_m=offsets,
        measured_m=dirty,clean_m=los,training_nlos=nlos,training_count=split)
    detail=[];summary=[]
    for key,(a,b) in choices.items():
        err=norm(survey[split:,None]-a)+b-dirty[split:]
        clean=norm(tags[split:,None]-a)+b-(geometric[split:]+offsets)
        for j in range(9):detail.append([key,j+1,*a[j],b[j]*1000,norm(a[j]-true[j])*1000,1000*(b[j]-offsets[j]),1000*np.sqrt(np.mean(err[:,j]**2))])
        summary.append([key,np.sqrt(np.mean(err**2))*1000,1000*np.percentile(abs(err),95),np.sqrt(np.mean(clean**2))*1000,
            np.median(norm(a-true))*1000,np.median(abs(b-offsets))*1000])
    pd.DataFrame(detail,columns='method anchor x_m y_m z_m offset_mm position_err_mm offset_err_mm test_rmse_mm'.split()).to_csv(out/'radio-anchors.csv',index=False)
    r=pd.DataFrame(summary,columns='method test_rms_mm test_p95_mm systematic_rms_mm med_site_mm med_offset_mm'.split())
    r.to_csv(out/'radio-summary.csv',index=False);print(r.round(3).to_string(index=False))
    return dict(fit_positions=split,test_positions=len(tags)-split,training_bias_count=int(nlos.sum()),training_nlos_m=.25,
        training_nlos_probability=.12,range_sd_m=.030,anchor_sd_m=.018,survey_sd_m=.0005,soft_scale_m=.045,
        note='Extension with a separate noise level, clear-path test set and known tag positions. Position errors and tag offsets are correlated.')
def crosscheck(out):
    from common import ROOT
    import subprocess
    sample=np.load(out/'pivot.npz')
    groups=['yaw','narrow','cradle']
    names='group x y z R00 R01 R02 R10 R11 R12 R20 R21 R22'.split()
    frame=np.vstack([np.column_stack([np.full(400,j+1),sample[key+'_position_m'],sample[key+'_R'].reshape(400,9)]) for j,key in enumerate(groups)])
    pd.DataFrame(frame,columns=names).to_csv(out/'octave-input.csv',index=False,float_format='%.17g')
    task=subprocess.run(['octave-cli','--no-init-file','--no-site-file','--no-history','--quiet',str(ROOT/'tests/pivot.m'),str(out)],capture_output=True,text=True)
    (out/'octave.log').write_text(task.stdout+task.stderr)
    task.check_returncode()
    table=np.loadtxt(out/'octave-out.csv',delimiter=',')
    match=pd.read_csv(out/'pivot-trials.csv').query('draw==0').set_index('case').loc[groups]
    diff=abs(table[:,1:]-match['rx ry rz cx cy cz residual_mm'.split()].to_numpy())
    assert diff.max()<1e-9
    print('Octave maximum absolute differences by column',diff.max(0))
    dump(out/'crosscheck.json',dict(columns='rx ry rz cx cy cz residual_mm'.split(),labels=groups,abs_max=diff.max(0)))
if __name__=='__main__':
    out=folder('calibration')
    a,b,c=[np.random.default_rng(k) for k in np.random.SeedSequence(SEED).spawn(3)]
    dump(out/'design.json',dict(root=SEED,clocks=clocks(a,out),axes=inertial(b,out),radio=radio(c,out)))
    crosscheck(out)
