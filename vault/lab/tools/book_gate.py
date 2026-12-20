from workbooks import chapter,md,py
def chapters():
    yield chapter(22,'Selection','The prior chooses the outlier',
        'When can a small residual be misleading? Check a constructed packet, 256 replicated gaps and a positive-bias model with a misspecified sign.',
        py("""
        d = pd.read_csv(run/'clusters/masking.csv').query('method=="hard"')
        assert np.array_equal(d.scalar_nis>9,d.rejected)
        display(d.groupby(['start','biased']).rejected.agg(['sum','size']))
        f = np.load(run/'clusters/inputs.npz')
        for k in range(9):
            a,b = [sorted(tuple(x) for x in f[g][:,:,k].T) for g in ['joint','shuffled']]
            assert a==b
        figure('gate-choice')
        """),
        md('### Which observations survived?\n\nConstruct reference intervals at a shared time using independent draws. The covariance in the error state has 15 dimensions and each radio vector has nine.'),
        py("""
        from scipy.stats import chi2
        label = 'joint-side'
        ex = np.load(run/'clusters'/f'{label}.npz')
        n = len(ex['nees'])
        assert ex['nis9'].shape==(20,n)
        for k,values in [(9,ex['nis9'][0]),(15,ex['nees'])]:
            lo,hi = chi2.ppf([.025,.975],n*k)/n
            print(f'{k:2} DOF   sample mean {values.mean():6.3f}   ideal interval [{lo:.3f}, {hi:.3f}]')
        used = ~ex['rejected']
        print('Retained marginal mean',ex['nis1'][used].mean())
        print('State coverage', (ex['nees']<=chi2.ppf(.95,15)).mean())
        figure('gate-transfer')
        """),
        md('### Check the analytical marginal posterior by direct integration\n\nSelect an observation vector. Give one shift to a possible group of links. Integrate over a non-negative shift, including the null group.'),
        py("""
        from scipy.integrate import quad_vec
        from scipy.stats import norm
        import mixture as model
        groups,prior = model.MODELS,model.WEIGHT
        y = np.array([.19,.01,-.02,.16,.15,.01,-.02,.14,0.])
        S = np.eye(9)*.06**2+np.ones((9,9))*.01**2
        def posterior(b):
            r = y-b*groups
            e = (r*np.linalg.solve(S,r.T).T).sum(1)
            return np.exp(-.5*e)*prior*norm.pdf(b,loc=model.MU,scale=model.TAU)
        unscaled,err = quad_vec(posterior,0,np.inf,epsabs=1.e-12)
        _,V,weights = model.moments(y[None],S[None])
        np.testing.assert_allclose(weights[0],unscaled/unscaled.sum(),atol=1.e-10)
        print('Most likely group index',weights.argmax(),'probability',weights.max())
        print('Smallest posterior variance eigenvalue',np.linalg.eigvalsh(V).min())
        """),
        py("""
        tab = pd.read_csv(run/'mixture/summary.csv')
        display(tab.pivot(index='case',columns='method',values='median_mm').round(2))
        figure('mixture-prior')
        """),
        md('These synthetic stress tests keep both accepted and rejected measurements visible. A model for a positive group shift can become harmful for inputs with either sign. The diagnostic control with fault labels discards every marked range. A debiased range could still carry geometry.'))
