from workbooks import chapter,md,py
def chapters():
    yield chapter(18,'Returns','Ten positions of a stationary object',
        'How tightly can a single fixed point explain all ten returns? Reanalyse external measurements independently of the online filter.',
        md("""**Public measurements** · K. Rijnieks, [Lighthouse Stylus: Tracking Characterization Dataset](https://doi.org/10.5281/zenodo.23338806), v2.1.0, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The public [GitLab archive](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084) remains unchanged. Recomputed quantities, bounds and figures below are local analyses. The authors' axis captures and cover trials were collected on different days."""),
        py("""
        from pathlib import Path
        import tarfile, io, hashlib
        meta = json.loads((run / 'stylus/provenance.json').read_text())
        archive = project / meta['archive']
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == meta['sha256']
        def read_data(suffix):
            with tarfile.open(archive) as f:
                (name,) = [s for s in f.getnames() if s.endswith('/data/' + suffix + '.csv')]
                blob = f.extractfile(name).read()
            assert hashlib.sha256(blob).hexdigest() == meta['digests']['data/' + suffix + '.csv']
            return pd.read_csv(io.BytesIO(blob))
        z = read_data('occlusion_recovery_2026-07-20')
        p = z[['X_m','Y_m','Z_m']].values * 1000
        D = np.linalg.norm(p[:,None,:] - p[None,:,:],axis=-1)
        i,j = np.unravel_index(D.argmax(),D.shape)
        center = (p[i] + p[j])/2
        r = np.linalg.norm(p - center,axis=1)
        assert np.isclose(r.max(),D.max()/2)
        print(f'Trials {i+1} and {j+1} set a {D.max():.3f} mm diameter. Best enclosing radius {r.max():.3f} mm.')
        figure('return-spread')
        """),
        md('The triangle inequality supplies the lower bound. The midpoint attains it for **these** ten returns. No pre-cover reference is present. The exact room error, movement during cover and reacquisition time cannot be read here.'),
        py("""
        from scipy.spatial.transform import Rotation
        a = read_data('2LHD_SessionA_raw')
        R = Rotation.from_quat(a[['qx','qy','qz','qw']].values)
        tip = R.apply(meta['reported_lever_m']) + a[['trk_X_m','trk_Y_m','trk_Z_m']].values
        original = a[['X_m','Y_m','Z_m']].values
        diff_um = np.linalg.norm(original - tip,axis=1) * 1e6
        assert diff_um.max() < 3
        P = original.reshape(60,60,3)*1000
        J = (np.diff(P,axis=1).var(axis=1).sum(axis=1)/2)**.5
        S = (P.var(axis=1).sum(axis=1))**.5
        print('Axis trial only. Coordinate reconstruction residual (µm)', round(diff_um.max(),3))
        print('Mean successive-difference statistic and spread (mm)',J.mean(),S.mean())
        display(pd.read_csv(run/'stylus/comparison.csv').round(4))
        figure('station-scale')
        """),
        md('The transfer check concerns rounding and conventions. A correct transform cannot validate an incorrect room frame. The adjacent-frame statistic includes motion in the reported solution, drift and possible filtering. It cannot identify which IMU a runtime used.'))
