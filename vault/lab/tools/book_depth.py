from workbooks import chapter,md,py
def chapters():
    yield chapter(24,'Depth','When the camera is satisfied',
        'How can a small residual accompany a large tip error? Compare the same OpenCV solver inputs, then hold eight image points fixed while changing the observation geometry. Synthetic rail, simulated centroids and fitted cameras.',
        py("""
        where = run/'pnp'
        v = pd.read_csv(where/'frames.csv.gz')
        affected = v.query('2 <= time_s < 3 and method=="vvs"')
        clean = affected[affected.case=='clean']
        assert len(clean)==456 and clean.front.all() and clean.rms_px.max()<.55
        print(f'{sum(clean.tip_mm>20)} misses with correct labels and residuals below 0.55 px.')
        display(pd.read_csv(where/'results.csv').query('phase=="fault" and method=="vvs" and guard in ["three","tight"]')[['case','guard','requested','eligible','issued','bad_tip','wall50']])
        figure('pose-screen')
        """),
        md('### What did the four shared labels buy?\n\nCount eligible times from the mask rather than from the estimate file. Columns are indexed from zero, so camera 2 is N3.'),
        py("""
        from itertools import combinations
        raw = np.load(run/'camera/centroids.npz')
        free = raw['visible']
        pairs = {f'{i}-{j}':np.where((free[:,:,i]&free[:,:,j]).sum(1)>=4)[0] for i,j in combinations(range(9),2)}
        assert sum(len(v) for v in pairs.values())==len(pairs['2-8'])==103
        r = pd.read_csv(where/'paired.csv.gz')
        display(r[r.screen].groupby('solver')[['tip_mm','rms_px','wall_mm']].quantile(.95).round(4))
        figure('pixel-depth')
        """),
        md(r"""### Translate every camera and every reconstructed point
        With projection $\pi(C_i(X-a_i))$, adding one common offset $h$ to $X$ and $a_i$ cancels. Test this symmetry by independent substitution with the fitted radial and tangential distortion. Reference positions stay fixed when scoring the error."""),
        py("""
        cal = np.load(run/'camera/calibration.npz')
        X = np.load(run/'mujoco/rail-optics.npz')['leds_m']
        def project(x,centre):
            q = (x-centre)@cal['C'][2].T
            a,b = np.moveaxis(q[...,:2]/q[...,2:],-1,0)
            k1,k2,p1,p2,k3 = cal['D'].ravel()
            s = a*a+b*b
            radial = 1+s*(k1+s*(k2+s*k3))
            ax = a*radial+2*p1*a*b+p2*(s+2*a*a)
            by = b*radial+p1*(s+2*b*b)+2*p2*a*b
            return np.stack([ax,by],-1)*np.diag(cal['K'])[:2]+cal['K'][:2,2]
        a = cal['a_m'][2]
        h = np.array([.03,0.,0.])
        shift = abs(project(X,a)-project(X+h,a+h)).max()
        assert shift<1e-9
        print(f'Largest pixel change after a 30 mm common translation = {shift:.2e} px')
        """),
        py("""
        q = pd.read_csv(where/'leverage.csv.gz').query('layout=="across"')
        left = q[q.cal=='fitted'].set_index('frame')
        right = q[q.cal=='shifted'].set_index('frame')
        assert left.gate.all() and right.gate.all()
        np.testing.assert_allclose(left.rms_px,right.rms_px,atol=1e-7)
        assert (left.tip_mm<20).all() and (right.tip_mm>20).all()
        display(q.groupby('cal')[['rms_px','tip_mm','wall_mm','three_sigma_mm']].quantile(.95).round(3))
        """),
        md('Use a control datum measured in the room independently of camera calibration. A locally precise estimate can still miss the drawing surface. The 0.55 px rule and local covariance are diagnostics for this fixture.'))
