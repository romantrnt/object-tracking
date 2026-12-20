from workbooks import chapter,md,py
def chapters():
    yield chapter(21,'Reentry','Where the room returns',
        'How far apart can two reports be after tracking resumes? Reanalyse [Niehorster, Li and Lappe, v1.0.0](https://doi.org/10.5281/zenodo.569884) and [Rijnieks, v2.1.0](https://doi.org/10.5281/zenodo.23338806). Both datasets are CC BY 4.0. Keep the experiments separate.',
        md('### Read a raw MAT file directly\n\nThe caption of Fig. 11c reports a large event at trial 18. MATLAB stores the time axis in the middle. Read it in place with h5py and compare five printed components.'),
        py("""
        import h5py, zipfile,io
        z = project/'library/datasets/ViveTestCodeData-v1.0.0.zip'
        with zipfile.ZipFile(z) as archive:
            path, = [k for k in archive.namelist() if '/figure 11c/cover_' in k]
            with h5py.File(io.BytesIO(archive.read(path))) as f:
                d = f['data'][:].mean(axis=1).T
        assert d.shape==(20,6)
        v = (d-d.mean(0))[:,1:]*[100,100,1,1,1]
        rows = np.flatnonzero((abs(v-[153,-57,6.2,18.6,-3.9]) <= [.5,.5,.05,.05,.05]).all(1))+1
        np.testing.assert_equal(rows,[19])
        display(pd.DataFrame(v,columns=['y cm','z cm','yaw °','pitch °','roll °'],index=range(1,21)).tail(5))
        """),
        md('### Compare a pair without aligning frames\n\nFor the two concurrent instruments, subtract positions in the same instrument and compare the lengths. Different lever arms and physical remount errors can still matter. In this file timeStamp is constant across 450 frames in a trial.'),
        py("""
        from scipy.io import loadmat
        with zipfile.ZipFile(z) as archive:
            k, = [k for k in archive.namelist() if k.endswith('20170111105759_20trials.mat')]
            data = loadmat(io.BytesIO(archive.read(k)),simplify_cells=True)['data']
        assert data.shape == (20,450)
        assert all(len({rec.timeStamp for rec in row})==1 for row in data)
        pair = []
        for name in ['vive','optical_heading']:
            p = np.array([[getattr(rec,name)[:3] for rec in row] for row in data]).mean(1)
            pair.append(1000*np.linalg.norm(p[2]-p[4]))
        np.testing.assert_allclose(pair,[817.349616,5.414888],atol=1e-5)
        print('Trials 3 and 5, separations in mm',np.round(pair,3))
        figure('paired-returns')
        """),
        md('### How many could share one centre?\n\nAny inlier set in a 20 mm ball must have pair distances at most 40 mm. This condition is necessary. An enclosing ball in three dimensions has at most four defining points. Verify the tighter result for the three and four best tip returns.'),
        py("""
        from scipy.spatial.distance import cdist
        from itertools import combinations
        a = pd.read_csv(run/'stylus/recoveries.csv')[['X_m','Y_m','Z_m']].to_numpy()*1000
        a -= a.mean(0)
        D = cdist(a,a)
        assert all(D[np.ix_(K,K)].max()>40 for K in combinations(range(10),4))
        center = (a[1]+a[4])/2
        assert set(np.flatnonzero(np.linalg.norm(a-center,axis=1)<=20)+1) == {2,5,10}
        radii = pd.read_csv(run/'vive/radius.csv')
        display(radii.query('fig=="fixed-tip"')[['n','r_mm','support','includes']].head())
        figure('return-radius')
        """),
        md('The shared centre is a hypothetical reference. These returns cannot reveal absolute tip error on a different device, the time to regain tracking, or the event frequency in a new installation.'))
