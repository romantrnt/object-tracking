from workbooks import chapter,md,py
def chapters():
    yield chapter(16,'Diversity','When two streams add information',
        'Keep pose count or scalar count fixed and test the effect of capture geometry. Each denominator includes every requested sample even when the fit failed.',
        py("""
        p=np.load(run/'diversity/pose-series.npz')
        for key in ['one50','pair25','relabeled','same_loss','staggered']:
            a=p[key+'_timing']
            x=p[key+'_tip']
            print(key,'messages',a[:,1].sum(),'held ms',10*np.count_nonzero(a[:,2]>80),'median peak',np.median(x.max(axis=0)))
        np.testing.assert_array_equal(p['pair25_tip'],p['relabeled_tip'])
        delta=p['staggered_tip'].max(0)-p['same_loss_tip'].max(0)
        assert len(delta)==64 and (delta<0).all()
        print('Median of paired changes',np.median(delta))
        figure('diversity')
        """),
        md('### Does a shared error average away?\n\nFor two inputs with variance one and correlation 0.9, the mean has variance 0.95. Treating the two inputs as independent would give 0.5. Check the dimensionless consistency measures on the same noise draws.'),
        py("""
        k=np.array([.5,.5])
        print('Correct variance',k@np.array([[1,.9],[.9,1]])@k,'independent assumption',k@k)
        display(pd.read_csv(run/'diversity/pose-summary.csv').set_index('case').loc[['pair25','rho_naive','rho_joint','common_bias']])
        """),
        md('### A point, six nominal scalar constraints\n\nCompute the errors from the fitted coordinates. Place each unavailable result in its own column, and compare the second solver only on previously unresolved positions.'),
        py("""
        tr=np.load(run/'diversity/scalar-input.npz')['truth']
        fit=np.load(run/'diversity/scalar-fit.npz')
        a=pd.read_csv(run/'diversity/scalar-trials.csv').query('condition=="screen"')
        for row in a.itertuples():
            err=1000*np.linalg.norm(fit['screen_'+row.plan]-tr,axis=1)
            assert np.isnan(err).sum()==row.missing and (err<=20).sum()==row.pass_20
            np.testing.assert_allclose(np.nanpercentile(err,95),row.p95_mm)
        display(a)
        display(pd.read_csv(run/'diversity/recovered.csv'))
        """),
        md('The scalar comparison concerns point localization at a known epoch. It says nothing about the roll of a body about one fixed tag.'))
