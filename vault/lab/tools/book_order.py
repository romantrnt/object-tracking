from workbooks import chapter,md,py

def chapters():
    yield chapter(27,'Order','Can the right path be late?',
        'Read the released UTrack3D example directly. Recompute all 1,664 errors without the tracking program, then reverse time. A second test freezes calibration at 40% of each recording.',
        md(r"""### The reference is a set of points
        The release aligns both paths. For each radio location $x_i$ it scores $\min_j \|x_i-y_j\|$, where $j$ can be anywhere in the optical crop. The statistic ignores the order of $i$. Here the samples come from the archived MATLAB arrays.
        """),
        py("""
        from zipfile import ZipFile
        import io, hashlib
        from scipy.io import loadmat
        folder = run/'channel'
        source = project/'library/datasets/UTrack3D/UTrack3D-main.zip'
        assert hashlib.sha256(source.read_bytes()).hexdigest() == 'f4733fe402ebfeb97bd27ac7a4cab622f3feb9430dc11e1b26141bf1f27eaf7a'
        with ZipFile(source) as z:
            v = loadmat(io.BytesIO(z.read('UTrack3D-main/matlab_analysis_scripts/results/tmp.mat')), squeeze_me=True)
        xyz, ref = v['aligned_est'], v['aligned_true']
        # Exhaustive search rather than the laboratory's KD tree
        d = np.array([np.linalg.norm(ref-p, axis=1).min() for p in xyz])
        np.testing.assert_allclose(d, v['errors'], rtol=0, atol=1.e-10)
        table = pd.read_csv(folder/'correspondence.csv').query("kind=='archive'")
        np.testing.assert_allclose(table.shape_mm, 1000*d, atol=1e-7)
        assert len(d) == 1664
        print(f'{len(d)} distances checked. Nearest-path P90 {np.percentile(d,90)*1000:.3f} mm.')
        figure('path-order')
        """),
        md("""### Keep the frame, change which point is scored
        Use the original crop starts as a shared zero. Receiver times are unwrapped from sequence logs. Interpolate the optical marker at those times. This probes sensitivity to ordering under a stated clock assumption. The data provide no common hardware trigger.
        """),
        py("""
        t = table.elapsed_s.to_numpy()
        raw = v['raw_true_positions']
        a,b,c,e = v['skips']
        clock = (np.arange(len(raw))-c)/120.
        target = np.column_stack([np.interp(t, clock, q) for q in raw.T])-raw[c:-e].mean(0)
        pairs = []
        for name, radio, shape in [('forward', xyz, d), ('back', xyz[::-1], d[::-1])]:
            same = 1000*np.linalg.norm(radio-target,axis=1)
            # CSV stamps are rounded to microseconds. Here the optical frame clock is exact.
            np.testing.assert_allclose(same, table[f'start_{name}_mm'], atol=.002, rtol=0)
            pairs.append([name, np.percentile(shape*1000,90), np.percentile(same,90), int((same>20).sum())])
        display(pd.DataFrame(pairs,columns=['Order','Path P90 (mm)','Time P90 (mm)','Over 20 mm']))
        """),
        md("""### Test the later part of the recording
        Compare two fits on exactly the same suffix. The full fit uses the entire recording. The early fit estimates a constant time offset, a rotation and a translation from the first 40%, followed by a 1.25 s separation. An optimistic reference remains possible because crop indices were supplied. The fit absorbs registration and marker effects.
        """),
        py("""
        frames = pd.read_csv(folder/'correspondence.csv').query("kind=='replay' and held_out")
        vals = frames.groupby('test')[['paired_mm','prefix_mm']].quantile(.9)
        scores = pd.read_csv(folder/'score.csv').query("kind=='replay' and segment=='later' and method=='prefix'")
        np.testing.assert_allclose(scores.p90_mm,vals.prefix_mm)
        display(vals.rename(columns={'paired_mm':'Full fit, later P90 (mm)','prefix_mm':'Early fit, later P90 (mm)'}))
        figure('path-holdout')
        """),
        md('Cao & Dhekne (2024), [UTrack3D data](https://doi.org/10.5281/zenodo.11496545), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reversed ordering, interpolation and held-out comparisons are new controls. See the [paper](https://doi.org/10.1145/3643832.3661881) for the original experimental context.'))
