from workbooks import chapter,py,md
def chapters():
    yield chapter(8,'Calibration','A deceptively small residual',
        'Compare a joint six-unknown pivot fit with a centred three-unknown system. Fit clock skew before an unseen minute and observe a later change of oscillator rate.',
        md(r"""### Pivot

Let $p_i+R_i r=c$. Stacking $[R_i,-I]$ recovers the body lever $r$ and the room pivot $c$. Octave also solves this full system by SVD. The main Python study removes $c$ by centring both sides."""),
        py("""
        a=np.load(run/'calibration/pivot.npz')
        octave=np.loadtxt(run/'calibration/octave-out.csv',delimiter=',')
        for j,name in enumerate(('yaw','narrow','cradle')):
            r=a[name+'_R']
            p=a[name+'_position_m']
            A=np.concatenate([r,-np.broadcast_to(np.eye(3),r.shape)],axis=2).reshape(-1,6)
            x=np.linalg.lstsq(A,-p.ravel(),rcond=None)[0]
            np.testing.assert_allclose(x,octave[j,1:7],atol=1e-10,rtol=0)
            print(name,'   lever (mm)',(x[:3]*1000).round(3))
        figure('pivot-fit')
        """),
        md('### Clock offset and rate\n\nRegress pulse times using centred products. Compare on records whose reference time exceeds 120 seconds. The changed-device column simulates an extra 90 ppm starting then.'),
        py("""
        f=pd.read_csv(run/'calibration/clock.csv')
        s=f[f.train]
        u=s.device_s - s.device_s.mean()
        rate=(u @ (s.reference_pulse_s-s.reference_pulse_s.mean()))/(u@u)
        offset=s.reference_pulse_s.mean()-rate*s.device_s.mean()
        check=f[f.truth_s>120]
        pred=check.device_s*rate+offset
        np.testing.assert_allclose(pred,check.pulse_s,rtol=0,atol=2e-9)
        print('Pulse fit P95 (ms)',np.percentile(abs(pred-check.truth_s),95)*1000)
        figure('device-time')
        """),
        md('### Verify against an independent dynamic input\n\nThe six calibration settings are known excitations along the positive and negative axes. Check the affine fit on the 100 Hz samples of the moving three-axis fixture.'),
        py("""
        inputs=np.load(run/'calibration/axes.npz')
        for name in ('accel','gyro'):
            y=inputs[name+'_measured'].reshape(6,150,3).mean(axis=1)
            b=y.mean(axis=0)
            level=inputs[name+'_targets'][0,0]
            M=(y[:3]-y[3:]).T/(2*level)
            fitted=np.linalg.solve(M,(inputs[name+'_test']-b).T).T
            np.testing.assert_allclose(fitted,inputs[name+'_corrected'],atol=1e-10,rtol=0)
            print(name,'corrected RMS',np.mean(np.sum((fitted-inputs[name+'_test_truth'])**2,axis=1))**.5)
        """))
