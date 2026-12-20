from workbooks import chapter,md,py
def chapters():
    yield chapter(19,'Dependence','How much evidence is in a pose stream?',
        'Sixty synthetic reports follow an initial position estimate. Every component has 8 mm marginal noise. Vary dependence while keeping the count fixed.',
        py("""
        d = pd.read_csv(run/'opaque/controls.csv')
        policy = pd.read_csv(run/'opaque/policy.csv')
        display(policy[['case','read_position','read_orientation','optical_age_ms','reason','independent_update']])
        assert set(policy.loc[policy.independent_update,'case']) == {'qualified','at_limit'}
        """),
        md('### Independent calculation of the variance of the average\n\nOne common random vector appears in every report and in the initial estimate. The remaining components of the reports have lag covariance proportional to 0.9 raised to the lag. The private part of the first estimate is independent.'),
        py("""
        k, f, rho = 60, .6, .9
        variance_ratio = f + (1-f)*(1+k+2*sum((k-i)*rho**i for i in range(1,k)))/(k+1)**2
        shared = d.query('n_reports == 60 and case == "shared"').set_index('method')
        expected = 3*(k+1)*variance_ratio
        np.testing.assert_allclose(expected, shared.loc['naive','expected_nees'])
        display(shared[['rmse_mm','mean_nees','within_95','independent_equiv']].round(4))
        figure('dependent-poses')
        """),
        md('### One point estimate, two uncertainties\n\nWith equal weights and identical marginal covariances, covariance intersection (CI) and naive averaging give the same centre. Repeat the coverage calculation on the saved draws.'),
        py("""
        from scipy.stats import chi2
        z = np.load(run/'opaque/errors.npz')
        for scenario in ('shared','offset'):
            arr = z[scenario+'_naive_mm']
            np.testing.assert_allclose(arr,z[scenario+'_ci_mm'])
            for method,v in [('naive',64/61),('ci',64)]:
                coverage = ((arr**2).sum(1) <= chi2.ppf(.95,3)*v).mean()
                row = d.query('n_reports==60 and case==@scenario and method==@method').iloc[0]
                assert np.isclose(coverage,row.within_95)
                print(scenario, method, f'{100*coverage:.2f}% inside')
        """),
        md('A shared 30 mm bias violates the unbiased-input assumption and defeats the covariance-only remedy. These are controls, with no inference about a particular tracking runtime.'))
