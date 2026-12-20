from workbooks import chapter,md,py
def chapters():
    yield chapter(7,'Centroids','Pixels, labels and a rigid body',
        'Check a downward camera calibration on points excluded from the fit. Reconstruct all 601 wall hits using the direct pixel fit and inspect the cost of a label fault.',
        py("""
        import cv2 as cv
        c = np.load(run/'camera/calibration.npz')
        i=8
        seen = np.isfinite(c['control_uv_px'][i,:,0])
        test = seen & ~c['fit_mask'][i]
        C = c['C'][i]
        uv = cv.projectPoints(c['control_m'][test],cv.Rodrigues(C)[0],-C@c['a_m'][i],c['K'],c['D'])[0][:,0]
        rms = np.sqrt(np.mean(np.sum((uv-c['control_uv_px'][i,test])**2,axis=1)))
        ref = pd.read_csv(run/'camera/survey.csv').iloc[i]
        assert abs(rms-ref.test_rms_px)<1e-8
        print('N9   ·  ',test.sum(),'test points   ·  ',round(rms,4),'px RMS')
        figure('centroids')
        """),
        md('Blue marks retained detections. Crosses denote blockage by the screen. Outlined circles denote a failed direction or image-boundary test. A rigid pose can use isolated single-camera detections after initialization.'),
        py("""
        poses = np.load(run/'camera/direct-poses.npz')
        gold = pd.read_csv(run/'mujoco/rail.csv').iloc[::10]
        for case in ['open','screen','grip']:
            r=poses[case+'_R']
            np.testing.assert_allclose(np.linalg.det(r),1,atol=1e-12,rtol=0)
            p=poses[case+'_p_m']
            axis=r[:,:,1]
            lam=(10-p[:,1])/axis[:,1]
            hit=(p+lam[:,None]*axis)[:,[0,2]]
            wall_mm=1000*np.linalg.norm(hit-gold[['wall_x_m','wall_z_m']].values,axis=1)
            stats=pd.read_csv(run/'camera/direct.csv').query("method == 'pixels' and case == @case").iloc[0]
            assert abs(np.percentile(wall_mm,95)-stats.wall_p95_mm)<1e-5
            print(case, '    P95', round(np.percentile(wall_mm,95),2),'mm')
        figure('pixel-fit')
        """),
        md('### Account for every slot\n\nA suppressed pose is an interruption. Report the conditional error among valid frames beside the missing count. The stress test permits the matcher to undo at most one transposition.'),
        py("""
        stress = pd.read_csv(run/'camera/identity-frames.csv')
        assert ((~stress.admitted | (stress.tip_mm>20)) == stress.failed).all()
        display(stress.groupby('fault').agg(slots=('t_s','size'),admitted=('admitted','sum'),
                wrong_kept=('wrong_admitted','sum'),interruptions=('failed','sum')))
        """),
        md('Try a stricter residual cutoff on the saved best and second-best fits. Preserve whole trajectories when comparing a change. No physical camera was used.'))
