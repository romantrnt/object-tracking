from workbooks import chapter,md,py
def chapters():
    yield chapter(13,'Grip','When the hand covers the optical array',
        'Rebuild a forward direction from the quaternion returned by Rust, then test whether counting uncovered LEDs predicts the availability and accuracy of a rigid pose.',
        py("""
        d=np.load(run/'abi/cases.npz')
        r=d['pose_wasm']
        x,y,z,w=r[:,9:13].T
        forward=np.c_[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)]
        np.testing.assert_allclose(forward,r[:,3:6],atol=2e-15,rtol=0)
        np.testing.assert_allclose(d['pose'][:,:3]+forward*d['pose'][:,6,None],r[:,:3],atol=4e-15,rtol=0)
        print('Valid wall hits',np.isfinite(r[:,13]).sum(),'of',len(r))
        print('Max error of the ten tilted IMU channels',abs(d['imu_wasm']-d['imu_ref']).max())
        """),
        md('### Turn the band into an observation mask\n\nThe uniform 36% band includes its endpoints. The same 601 exposures are reused at every grip. Every missing frame counts against the hit yield.'),
        py("""
        data=pd.read_csv(run/'abi/grip-direct.csv')
        axial=np.array([9,31,56,87,18,38,67,78])
        masks=((abs(data.center_pct.to_numpy()[:,None]-axial)>18)&
               (np.arange(8)<data.installed.to_numpy()[:,None]))
        np.testing.assert_array_equal(masks.sum(1),data.free)
        np.testing.assert_array_equal(masks@(2**np.arange(8)),data['mask'])
        figure('grip')
        display(data.groupby('installed')[['pose','tip_20','wall_20','direct_wall_20']].sum())
        """),
        md('### Isolate the solver\n\nFor mask 51, test the direct fit against its stored per-frame errors. The four surviving labels are all in the rear 38% of the object.'),
        py("""
        c=data.query('installed==8 and center_pct==69').iloc[0]
        a=np.load(run/'abi/grip-pixels.npz')
        e=a[str(int(c['mask']))][:,1]
        np.testing.assert_allclose(np.percentile(e,95),c.direct_wall95)
        assert (e<=20).sum()==c.direct_wall_20
        assert np.all(data.pose==data.direct_pose)
        display(data.query('center_pct in [50,69]')[['installed','center_pct','free','pose','p95_wall_mm','direct_wall95','wall_20','direct_wall_20']])
        """),
        md('The solver starts from triangulated labels. Failure to initialize is recorded. More emitters change the usable geometry, even at the same grip and the same exposure.'))
