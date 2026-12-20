from workbooks import chapter,md,py
def chapters():
    yield chapter(17,'Ambiguity','One history, two wall hits',
        'Could a perfect range solver select between two motions when the gyro bias is unknown? Use a simulated counterbalanced carriage and an independent symbolic check.',
        py("""
        import sympy as sp
        t,w,r,g = sp.symbols('t w r g', real=True)
        angle = w*t
        R = sp.rot_axis3(-angle)
        tag = sp.Matrix([sp.Rational(9,2)+t/2,5,sp.Rational(3,2)])
        arm = sp.Matrix([0,-r,0])
        p = tag - R*arm
        f = sp.simplify(R.T * (p.diff(t,2) + sp.Matrix([0,0,g])))
        assert f == sp.Matrix([0,-r*w**2,g])
        assert sp.simplify(f-f.subs(w,-w)) == sp.zeros(3,1)
        display(f)
        """),
        md('### Independent observations from the passive fixture\n\nRead two runs of the MuJoCo model. The raw gyro distinguishes the turns until an equal and opposite constant bias is added in software. The body is balanced about the tag, with the IMU 80 mm forward.'),
        py("""
        a = np.load(run/'ambiguity/mechanical.npz')
        for key in ['reported_gyro','specific_force','ranges_m']:
            np.testing.assert_allclose(a[key][0],a[key][1],rtol=0,atol=1.e-10)
        assert not np.allclose(*a['true_gyro'])
        for key in ['center_m','tip_m','wall_xz_m']:
            delta = np.linalg.norm(np.diff(a[key][:,-1],axis=0))*1e3
            print(f'{key:<12}  separation {delta:9.4f} mm     lower bound {delta/2:9.4f} mm')
        np.testing.assert_allclose(delta,10000*np.tan(np.deg2rad(1)),atol=1e-8)
        figure('same-history')
        """),
        md('### A finite window of ranges\n\nThese are different, discretized test trajectories. Reconstruct the rank and the strength of a one-degree yaw perturbation after other columns absorb what they can. No pose prior is appended.'),
        py("""
        m = np.load(run/'ambiguity/window.npz')
        for motion in ['still','cruise','surge','turn','rich']:
            A = m[motion+'_single_2000_A']
            assert A.shape == (369,15)
            s = np.linalg.svd(A,compute_uv=False)
            rank = sum(s > 1.e-8*s[0])
            B = np.delete(A,8,axis=1)
            yaw = A[:,8]
            score = np.linalg.norm(yaw-B@np.linalg.pinv(B,rcond=1.e-8)@yaw)
            print(f'{motion:8} rank {rank:2} / 15     above unit noise {sum(s>=1):2}    residual yaw {score:.5f}')
        figure('window-modes')
        """),
        md('The spectrum changes with the motion, unit scales, lever and clock. An exact continuous-time counterexample and a full-rank local experiment on another motion are compatible.'))
