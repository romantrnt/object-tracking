from workbooks import chapter,md,py
def chapters():
    yield chapter(14,'Sweeps','A receiver crosses a moving plane',
        'Verify the event equation without the pose solver. Compare the observed geometry with a constant station timing offset. This is a synthetic two-plane model, independent of commercial scanner timing.',
        py("""
        import numpy as np
        q=np.load(run/'sweeps/input.npz')
        truth=np.load(run/'sweeps/truth.npz')
        phi=100*np.pi*(truth['time']-q['nominal'])
        n=q['ray']*np.cos(phi)[...,None]-q['axis']*np.sin(phi)[...,None]
        residual=(n*(truth['point']-q['source'])).sum(-1)
        assert abs(residual).max()<2e-11
        print('Candidate crossings',residual.size,'   max plane residual (m)',abs(residual).max())
        figure('sweeps')
        """),
        md('### A station pair with only one optical path\n\nCheck the actual event mask and independently compute the worst local uncertainty assuming 0.5 µs timing noise. Keep the translation and the 0.18 m scaled angle in the same units.'),
        py("""
        m=np.load(run/'sweeps/fit.npz')
        np.testing.assert_array_equal(m['one_mask'],m['two_mask'])
        raw=pd.read_csv(run/'sweeps/gated.csv')
        den=raw.min_singular_per_m.to_numpy()
        weak=np.divide(1000*100*np.pi*0.5e-6,den,out=np.full_like(den,np.inf),where=den>0)
        np.testing.assert_allclose(weak,raw.weak_mm,rtol=1e-9)
        display(raw.assign(tip_pass=raw.tip_mm<=20,hit_pass=raw.wall_mm<=20)
          .groupby('case')[['accepted','keep','tip_pass','hit_pass']].sum())
        """),
        md('### Estimate the unknown N3 phase on a separate static survey\n\nReserve one point in four. Use only the measured control coordinates in this fit.'),
        py("""
        d=np.load(run/'sweeps/phase.npz')
        u=d['control_m']-d['station']
        theta=np.arctan2(u@d['ray'].T,u@d['axis'].T)
        y=(d['delay_s']-theta/(100*np.pi))*1e6
        fit=d['training']
        phase=y[fit].mean()
        rmse=np.sqrt(np.mean((y[~fit]-phase)**2))
        check=json.loads((run/'sweeps/calibration.json').read_text())
        np.testing.assert_allclose([phase,rmse],[check['estimate_us'],check['heldout_rms_us']],atol=1e-10)
        print(f'Estimated offset {phase:.4f} µs   ·   held-out RMS {rmse:.4f} µs')
        display(pd.read_csv(run/'sweeps/decision.csv').query('case in ["screen","offset","corrected"]'))
        """),
        md('A small local noise scale cannot diagnose the constant offset. The geometry test alone retained every offset frame.'))
