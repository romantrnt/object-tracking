from workbooks import chapter,md,py
def chapters():
    yield chapter(12,'Surface','A plane, a panel and a foreground obstruction',
        'Check the paneled wall independently with a continuous root solver. Open3D ran in the installed geometry environment. This notebook reads its ray and triangle results in the research environment.',
        py("""
        d=np.load(run/'surface/hits.npz')
        print('Rays',len(d['ms']),'  ·   intercepted',d['blocked'].sum())
        figure('panel')
        """),
        md('### Test the mesh against an analytic intersection\n\nThe smooth test surface is known in simulation. Use a bracketed Brent solve on a subset without consulting the mesh indices.'),
        py("""
        from scipy.optimize import brentq
        def depth(x,z):
            return 10+.018*(x-5)-.011*(z-1.5)+.05*np.sin(np.pi*x/10)*np.sin(np.pi*z/3)
        hits=[]
        pick=np.arange(0,len(d['ms']),19)
        for i in pick:
            o,q=d['origin'][i],d['direction'][i]
            def f(t):
                x,y,z=o+t*q
                return y-depth(x,z)
            hits.append(o+brentq(f,0.,14.)*q)
        np.testing.assert_allclose(hits,d['reference'][pick],rtol=0,atol=1e-10)
        for name in ('flat','survey','fine'):
            print(name, 'P95 XZ error, mm',round(np.percentile(d[name+'_xz_mm'],95),4))
        """),
        md('### A nearer surface changes the validity flag\n\nThe baffle occupies Y = 8 m, 4.25 ≤ X ≤ 5.20 m and 0 ≤ Z ≤ 1.85 m. A hit there is unavailable on the intended wall.'),
        py("""
        o,q=d['origin'],d['direction']
        crossing=o+q*((8-o[:,1])/q[:,1])[:,None]
        blocked=((crossing[:,[0,2]] >= [4.25,0]) & (crossing[:,[0,2]] <= [5.2,1.85])).all(axis=1)
        np.testing.assert_array_equal(blocked,d['blocked'])
        assert np.max(abs(d['mixed'][blocked,1]-8.))<3e-6
        print('Usable wall samples',np.count_nonzero(~blocked))
        """))
