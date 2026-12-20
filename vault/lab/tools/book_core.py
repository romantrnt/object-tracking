"""Executable derivations and checks, each deliberately using an independent route."""
from workbooks import chapter,md,py

def chapters():
    yield chapter(2,'Geometry','Where is the missing coordinate?',
        'Reconstruct the selected four-ray solution from orthogonal projectors. Then change the survey frame while keeping every measured direction.',
        md(r"""### One camera loses one degree of freedom

For a target displacement $x$ and unit bearing $u=x/\|x\|$, the derivative of the direction is $(I-uu^T)/\|x\|$. Radial displacement lies in its null space. Differentiate first, then test the analytic projector."""),
        py("""
        import sympy as sp
        x = sp.Matrix(sp.symbols('x y z', real=True))
        d = sp.sqrt(x.dot(x))
        u = x/d
        J = u.jacobian(x)
        assert sp.simplify(J - (sp.eye(3)-u*u.T)/d) == sp.zeros(3)
        assert sp.simplify(J*x) == sp.zeros(3,1)
        print('Bearing rank at (2,3,4) =', J.subs(dict(zip(x,[2,3,4]))).rank())
        figure('room-slice')
        """),
        md('### Solve the noisy intersection\n\nUse inverse squared distance from the prior as a weight for each ray. The stored reconstruction used stacked cross products and SVD. Here the three normal equations fit the position directly.'),
        py("""
        rays = np.load(run / 'geometry/rays.npz')
        nodes = np.asarray(json.loads((run/'raw/chain_schema.json').read_text())['anchors_m'])
        row = np.arange(len(rays['bearing']))[:,None]
        ids = rays['selected_nodes'] - 1
        b = rays['bearing'][row,ids]
        X = nodes[ids]
        d2 = ((rays['prior_m'][:,None] - X)**2).sum(axis=-1)
        A = (np.eye(3) - b[...,None]*b[...,None,:]) / d2[...,None,None]
        rhs = (A @ X[...,None]).sum(axis=1)
        fit = np.linalg.solve(A.sum(axis=1),rhs)[...,0]
        np.testing.assert_allclose(fit, rays['pick'], atol=1e-10, rtol=0)
        mm = 1000*np.linalg.norm(fit - rays['truth_m'],axis=1)
        print('Selected four P95, mm', np.round(np.percentile(mm,95),4))
        figure('bearing-trials')
        """),
        md('### Gauge freedom\n\nA rigid shift of all origins translates the minimizer by exactly the same amount. A separate surveyed control point is needed to expose this frame error.'),
        py("""
        shift = np.array([.03,0.,0.])
        np.testing.assert_allclose(rays['all']+shift, rays['common'], atol=1e-9, rtol=0)
        error = 1000*np.linalg.norm(rays['common'] - rays['truth_m'],axis=1)
        assert (error > 20).all()
        print('Violations with a 30 mm frame shift', len(error))
        """))
    yield chapter(3,'Square-root','A correction without a covariance inverse',
        'Audit a scalar UWB update at an off-centre antenna. Compare the right-rotation derivative with numerical perturbations, then compare the square root with a full Joseph covariance.',
        md(r"""### The antenna is displaced

For a right perturbation $R\exp([\delta\theta]_\times)$, define $\ell=(0,-0.08,0)$ m and $u=(p+R\ell-a)/\|p+R\ell-a\|$. The range derivative has blocks $[u^T,\ 0,\ -u^TR[\ell]_\times,\ 0,\ 0]$."""),
        py("""
        from scipy.spatial.transform import Rotation
        import sqrt_filter as sf
        from common import NODES, TAG
        data = np.load(run / 'raw/chain_sensors.npz')
        x = sf.initialize(*[data[k][:1] for k in ['p0','v0','r0']])
        dist,H = sf.range_model(x.p,x.r,NODES[0])
        def rho(step):
            q = x.r[0] @ Rotation.from_rotvec(step[6:9]).as_matrix()
            return np.linalg.norm(x.p[0]+step[:3]+q@TAG-NODES[0])
        step = 1e-6
        num = np.array([(rho(e*step)-rho(-e*step))/(2*step) for e in np.eye(15)])
        np.testing.assert_allclose(H[0,0],num,atol=2e-9,rtol=0)
        print('Largest derivative discrepancy',np.max(abs(H[0,0]-num)))
        """),
        md('### Independent reference update\n\nEvaluate a +40 mm innovation with 60 mm standard deviation. For the tangent reset integrate the right Jacobian numerically with Gauss–Legendre quadrature.'),
        py("""
        H = H[0]
        P = x.root[0] @ x.root[0].T
        K = (P@H.T)/(H@P@H.T + .060**2)
        A = np.eye(15)-K@H
        joseph = A@P@A.T + (.060**2)*K@K.T
        angle = .040*K[6:9,0]
        u,w = np.polynomial.legendre.leggauss(8)
        G = np.eye(15)
        G[6:9,6:9] = sum(wi*Rotation.from_rotvec(-(ui+1)*angle/2).as_matrix()/2
                          for ui,wi in zip(u,w))
        after,nis,drop = sf.ranging(x,dist+.040,NODES[0])
        P_after = after.root[0]@after.root[0].T
        np.testing.assert_allclose(P_after,G@joseph@G.T,atol=1e-16,rtol=0)
        assert np.linalg.eigvalsh(P_after).min() > 0
        print('NIS',round(nis.item(),4),'  Frobenius discrepancy',np.linalg.norm(P_after-G@joseph@G.T))
        """),
        md('### Calibration on repeated trials\n\nThe reference band assumes 32 independent Gaussian 15-dimensional state errors. Inspect each condition separately. A large mismatch can arise even when the median position error looks acceptable.'),
        py("""
        from scipy.stats import chi2
        bounds = chi2.ppf([.025,.975], 32*15)/32
        s = pd.read_csv(run / 'sync/summary.csv').query('duration_ms == 2000').copy()
        s['inside_reference_band'] = s.mean_nees.between(*bounds)
        print('Mean NEES reference band', bounds.round(3))
        display(s[['mode','median_peak_mm','mean_nees','inside_reference_band']].round(3))
        """))
    yield chapter(4,'Late-packets','Rewind to capture time',
        'Replay the first trial from sparse sensor files. The estimator only receives priors and observations. Compare the final published tip and the later display point against separate truth arrays.',
        py("""
        from synthetic import Sensors
        from navigation import replay, standard
        from scipy.spatial.transform import Rotation
        raw = np.load(run / 'raw/chain_sensors.npz')
        z = {k:raw[k][:1] for k in ['p0','v0','r0']}
        z['imu'] = raw['imu'][:,:1]
        for k in ['ir','lh','range_m']:
            seq = raw[k][:,:1]
            dense = np.full((len(z['imu'])+1,*seq.shape[1:]), np.nan)
            dense[raw[k+'_capture_ms']//10] = seq
            z[k] = dense
        sensor = Sensors(**z)
        states, mask, _, _, depth, events = replay(sensor,standard('chain','ranges'),full_checkpoints=(155,351))
        print(len(states),'emissions. Maximum rewind',10*depth.max(),'ms')
        figure('packet-clocks')
        """),
        md('### Slot alignment\n\nA capture at 1.50 s arrives at 1.55 s. Keep the original emissions at 1.50–1.54 s unchanged. Indices below use tick one for the first published state.'),
        py("""
        assert (155,150,150,'u') in events
        gold = np.load(run/'raw/chain_truth.npz')
        true_tip = gold['p'] + .18*gold['r'][:,:,1]
        est = np.array([s.tip()[0] for s in states])
        error = 1000*np.linalg.norm(est-true_tip[1:421],axis=1)
        published = pd.read_csv(run/'chain/ranges.csv')
        np.testing.assert_allclose(error,published.tip_mm,atol=1e-8,rtol=0)
        display(published.query('1480 <= time_ms <= 1560')[['time_ms','fresh','replayed','tip_mm']].round(3))
        """),
        md('### Reconstruct the 30 ms forecast\n\nPropagate the centre at constant velocity, rotate by the latest bias-corrected rate and trace the positive Y ray. Verify that this run stays inside the 10 × 3 m rectangle.'),
        py("""
        def plane(centre, rotation):
            d = rotation[:,:,1]
            t = (10-centre[:,1])/d[:,1]
            p = (centre+t[:,None]*d)[:,[0,2]]
            assert np.all(t > .18) and ((p>=0)&(p<=[10,3])).all()
            return p
        p,v,R,bg = (np.array([getattr(s,name)[0] for s in states]) for name in ('p','v','r','bg'))
        pred_R = R @ Rotation.from_rotvec(.03*(sensor.imu[:,0,3:]-bg)).as_matrix()
        hit = plane(p+.03*v,pred_R)
        aim = plane(gold['p'][4:],gold['r'][4:])
        new_error = 1000*np.linalg.norm(hit-aim,axis=1)
        np.testing.assert_allclose(new_error,published.predict30_mm,atol=1e-8,rtol=0)
        figure('paired-fusion')
        """))
    yield chapter(5,'Bias','When a large fault is easier',
        'Use the same 64 draws for every intervention. Is a hard rejection gate reliable for a smaller bias? Compare paired changes and inspect the timing confound.',
        py("""
        trials = pd.read_csv(run/'extensions/trials.csv')
        peaks = trials.pivot(index='draw',columns='mode',values='tip_mm')
        assert peaks.shape == (64,52) and not peaks.isna().any().any()
        np.testing.assert_allclose(peaks.plain_000,peaks.ranges)
        p = peaks.filter(regex='^gate_').median()
        print('Largest hard-gate median', p.idxmax(), f'{p.max():.2f} mm')
        figure('weak-bias')
        """),
        md('### Resample pairs, preserving the control trajectory\n\nUse a new resampling seed. The resulting percentile interval only quantifies variation among the synthetic draws on this path.'),
        py("""
        rng = np.random.default_rng(839)
        ix = rng.integers(0,len(peaks),size=(15000,len(peaks)))
        rows=[]
        for key in ('090','180','450'):
            d = (peaks['gate_'+key]-peaks['plain_'+key]).to_numpy()
            lo,hi = np.percentile(np.median(d[ix],axis=1),[2.5,97.5])
            rows.append((int(key),np.median(d),lo,hi,(d<0).sum()))
        display(pd.DataFrame(rows,columns=['offset_mm','change_mm','lo','hi','wins']).round(2))
        """),
        py("""
        clocks=['ranges','receipt_u','receipt_i','receipt_l','receipt_il','receipt_ilu','jitter','jitter_receipt']
        display(peaks[clocks].median().round(2).rename('median tip peak (mm)').to_frame())
        """),
        md('The receipt-time control shifts optical poses before darkness too. Regrouping these shifts separates the radio error from an inherited velocity or attitude error.'))
    yield chapter(6,'Mechanics','A stationary tip and a moving ray',
        'Load the actual MJCF fixture and integrate it again. Test the IMU at the centre against the kinematics of the offset pivot.',
        py("""
        import mujoco as mj
        model = mj.MjModel.from_xml_path(str(run/'mujoco/pivot.xml'))
        d = mj.MjData(model)
        rows=[]
        for tick in range(6001):
            mj.mj_forward(model,d)
            rows.append([d.time, *d.sensor('tip_m').data, d.sensor('spin_radps').data[0],
                         *d.sensor('specific_force').data, d.sensor('wall_range_m').data[0]])
            if tick<6000: mj.mj_step(model,d)
        a=np.array(rows)
        tip_mm = 1000*np.linalg.norm(a[:,1:4]-a[0,1:4],axis=1)
        assert max(tip_mm) < 1e-7 and model.nsensor == 11
        print(f'Fixed tip  ·  largest excursion {tip_mm.max():.2e} mm  ·  {model.nsensor} sensors')
        figure('mechanical-lever')
        """),
        md(r"""### A second kinematic check

With $r=(0,-0.18,0)$ m from pivot to IMU, a pure yaw motion gives $f_x=0.18\dot\omega$, $f_y=0.18\omega^2$, $f_z=g$. Exclude the endpoints from the centred difference."""),
        py("""
        spin = a[:,4]
        expected = np.column_stack([.18*np.gradient(spin,model.opt.timestep), .18*spin**2, np.full(len(a),9.80665)])
        residual = np.linalg.norm(expected-a[:,5:8],axis=1)[1:-1]
        assert residual.max() < 5e-6
        df = pd.read_csv(run/'mujoco/pivot.csv')
        np.testing.assert_allclose(a[:,8],df.wall_range_m,atol=1e-9,rtol=0)
        print('Max residual, m/s²',residual.max(),'  Wall travel in X, m',np.ptp(df.wall_x_m.to_numpy()))
        """),
        md('The constrained hinge demonstrates the lever arm. It cannot constrain the Z component of an unknown offset from yaw alone. Try a second nonparallel rotation axis in the calibration experiment.'))
