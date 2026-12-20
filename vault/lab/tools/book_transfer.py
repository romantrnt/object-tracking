from workbooks import chapter,py,md
def chapters():
    yield chapter(9,'Transfer','From the moving carriage to a decision',
        'Check the integration of real MuJoCo sensor outputs and compare two release decisions on the same 32 synthetic streams.',
        py("""
        import pandas as pd
        d=pd.read_csv(run/'transfer/preintegration.csv')
        assert d.groupby('method').size().eq(601).all()
        peaks=d.groupby('method').tip_mm.max()
        print(peaks.round(4))
        figure('rail-study')
        """),
        md('### Every pair has an identity\n\nIdentify a trial by its random draw. Use the same motion and noise, change only the availability of ranges, and inspect both the peak and the binary pass outcome.'),
        py("""
        pairs=pd.read_csv(run/'transfer/draws.csv').pivot(index='draw',columns='mode',values='tip_mm')
        x,y=pairs.pixels_blackout,pairs.pixels_ranges
        assert (y<x).sum()==20
        print('Median paired change (mm)',round((y-x).median(),3))
        display(pd.crosstab(x<=20,y<=20,rownames=['coast passes'],colnames=['radio passes']))
        display(pairs.loc[(x<=20)!=(y<=20),['pixels_blackout','pixels_ranges']].round(2))
        """),
        md('### Fit the observation covariance offline\n\nUse the last 180 calibration poses. Express the local tangent errors in radians when forming the mixed-unit matrix. Read its factor back and reconstruct the covariance.'),
        py("""
        opt=np.load(run/'transfer/centroid-poses.npz')
        a=np.column_stack([opt['fit_pos_error_m'],opt['fit_angle_error_rad']])
        L=np.array(json.loads((run/'transfer/correlation.json').read_text())['train_factor'])
        target=(a-a.mean(0)).T@(a-a.mean(0))/(len(a)-1)
        np.testing.assert_allclose(L@L.T,target,atol=1e-16,rtol=0)
        print('Position X vs local roll correlation',np.corrcoef(a.T)[0,4])
        display(pd.read_csv(run/'transfer/weights.csv')[['mode','weight','median_peak_mm','pass_count','mean_nees']].round(3))
        """),
        md('The full covariance is mathematically coherent but its visible-state NEES exceeds that of the centred diagonal estimate. One fitted segment may not describe the geometry over an entire route.'))
