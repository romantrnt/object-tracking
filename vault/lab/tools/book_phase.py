from workbooks import chapter,md,py

def chapters():
    yield chapter(28,'Phase','What survives a missing phase sample?',
        'Compare the return rule in the UTrack3D code with three changes. Channel impulse responses are recorded, the extra erasures are artificial. A wavelength is a path-difference unit.',
        md(r"""### A noiseless witness
        A board advances by 0.24 radians per packet. Lose three packets. A prediction advances the running phase by $3 \times 0.24$ radians before the fourth packet returns. Its observation spans all four intervals.
        """),
        py("""
        wavelength = 299792458 / 3.993e9
        mm = 1000 * wavelength / (2*np.pi)
        advance = .24
        actual = 4 * advance
        added = 3 * advance + actual
        print(f'Repeated motion gives {mm*(added-actual):.3f} mm extra path difference')
        base = run/'channel'
        d = pd.read_csv(base/'returns.csv')
        w = lambda a: (a+np.pi)%(2*np.pi)-np.pi
        extra = d.query("policy=='released'")
        np.testing.assert_allclose(w(extra.predicted_excess_mm/mm)*mm, extra.residual_mm, atol=1e-7)
        assert len(extra)==80 and (extra.residual_mm.abs()>.1).sum()==79
        print('Verified 80 observed returns and the projected increment')
        figure('phase-return')
        """),
        md(r"""### Count possible branches
        Path difference changes at most twice as fast as the phase centre in a direct-path model. A missing observation widens the interval. Use the actual gaps in the receiver that reported each return.
        """),
        py("""
        g = pd.read_csv(base/'observed-gaps.csv')
        bound = 2*.65*g.gap_ms.to_numpy()+4.
        m = g.observed_change_mm.to_numpy()
        ks = np.arange(-12,13)
        counts = (abs(m[:,None]+1000*wavelength*ks)<=bound[:,None]).sum(1)
        np.testing.assert_array_equal(counts,g.candidates)
        print('Ambiguous impulses',int((counts>1).sum()),'of',len(g))
        p = pd.read_csv(base/'phase-scores.csv').query("alignment=='refit'")
        display(p.pivot(index='test',columns='policy',values='p90_mm').round(2))
        display(pd.read_csv(base/'desk.csv').query('test==3'))
        """),
        md('The predicted branch leaves the declared work volume on every scored frame of example 3. The early fit cannot turn those coordinates into a valid desk track. Cao and Dhekne, [2024 data](https://doi.org/10.5281/zenodo.11496545), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).'))
