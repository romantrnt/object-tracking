from workbooks import chapter,md,py
def chapters():
    yield chapter(23,'Flight','How a range difference changes sign',
        'One real flight from the UTIL v1.0 archive. Rebuild the moving antenna in survey coordinates. Is a complete eight-edge cycle evidence of a good position?',
        md('Zhao, Goudar, Qiao and Schoellig, [UTIL](https://arxiv.org/abs/2203.14471), constellation 4, trial 6, TDOA 2, trajectory 1. The estimator only sees the radio and survey. Vicon arrived onboard and supplied the flight controller. Reference timing and control are limitations.'),
        py("""
        folder = project / 'library/datasets/UTIL-v1'
        records = run if (run/'tdoa/series').is_dir() else project/'runs'/os.environ.get('OT_FLIGHT','util-data')
        if not (records/'tdoa/series').is_dir():
            raise RuntimeError('In lab run python tools/data.py fetch util and python run.py util util-data first')
        key = 'const4-trial6-tdoa2-traj1'
        raw = pd.read_csv(folder / (key + '.csv.gz'))
        rf = raw[['t_tdoa','idA','idB','tdoa_meas']].dropna()
        body = raw[['t_pose','pose_x','pose_y','pose_z','pose_qx','pose_qy','pose_qz','pose_qw']].dropna()
        import gzip, io
        sites = np.load(io.BytesIO(gzip.decompress((folder/'anchor_const4.npz.gz').read_bytes())))['an_pos']
        print(f'{len(body):,} optical poses    {len(rf):,} differences    Median optical step {1000*np.median(np.diff(body.t_pose)):.3f} ms')
        figure('difference-flight')
        """),
        md(r"""### Rotate the antenna offset without a matrix library
        For a unit quaternion with vector part $u$ and scalar $w$, use $Rr=r+2u\times(wr+u\times r)$. Build one interpolation per coordinate and mask missing brackets. In the archive these time columns are in seconds. Each stream has its own row count."""),
        py("""
        p = body.iloc[:,1:4].to_numpy()
        q = body.iloc[:,4:].to_numpy()
        q /= np.linalg.norm(q,axis=1)[:,None]
        u,w = q[:,:3],q[:,3:]
        r = np.array([-12.45,1.27,90.80]) / 1000
        tag = p+r+2*np.cross(u,w*r+np.cross(u,r))
        t, stamp = rf.t_tdoa.values, body.t_pose.values
        ref = np.array([np.interp(t,stamp,c) for c in tag.T]).T
        k = np.clip(np.searchsorted(stamp,t,side='right'),1,len(stamp)-1)
        good = (t>=stamp[0]) & (t<=stamp[-1]) & (stamp[k]-stamp[k-1] <= .02)
        length = lambda idx: np.linalg.norm(ref-sites[idx.to_numpy(dtype=int)],axis=1)
        residual = rf.tdoa_meas.values - length(rf.idB) + length(rf.idA)
        residual[~good] = np.nan
        review = np.load(records / 'tdoa/series' / (key+'.npz'))
        np.testing.assert_allclose(review['residual_m'],residual,atol=1e-11,rtol=0,equal_nan=True)
        print(f'Verified {good.sum():,} differences, excluded {(~good).sum():,} for the reference. P95 of magnitude {1e3*np.nanquantile(abs(residual),.95):.1f} mm.')
        """),
        md('### Add the eight medians\n\nThe true ranges telescope for a simultaneous cycle. Any additive delay specific to an anchor telescopes too. Here the observations are asynchronous within each 100 ms interval.'),
        py("""
        result = pd.read_csv(records / 'tdoa/two-starts.csv.gz')
        flight = result[result.key == key].reset_index(drop=True)
        ring = rf[rf.idB==(rf.idA+1)%8].copy()
        ring['slot'] = np.floor(ring.t_tdoa / .1).astype(int)
        edges = ring.pivot_table(index='slot',columns='idA',values='tdoa_meas',aggfunc='median')
        closure = abs(edges.reindex(index=flight.index,columns=range(8)).sum(axis=1,min_count=8))*1e3
        np.testing.assert_allclose(closure,flight.closure_mm,equal_nan=True,atol=1e-5)
        limit = json.loads((records/'tdoa/window-design.json').read_text())['training_limit_mm']
        tests = flight.issued & flight.ref & (closure <= limit)
        print(f'{tests.sum()} comparable single-start solutions pass closure. Largest miss {flight.error_mm[tests].max():.0f} mm.')
        display(flight.loc[tests,['t','count','closure_mm','error_mm','final_mm']].nlargest(4,'error_mm').round(2))
        figure('difference-cycle')
        """),
        md('The left panel uses one start and holds out the flight used for the threshold. The right uses both modes, two initializations and a post hoc volume guard. Distinct populations.'),
        py("""
        valid = result.release & result.ref
        x = result.loc[valid,['tag_x','tag_y','tag_z']].values
        h = result.loc[valid,['ref_x','ref_y','ref_z']].values
        err = np.linalg.norm(x-h,axis=1)*1000
        np.testing.assert_allclose(err,result.final_mm[valid],atol=3e-5,rtol=0)
        assert len(result)==49554 and sum(err<=20)==55
        print(f'Of {len(result):,} requested intervals, {(~result.release).sum()} withheld, {(result.release&~result.ref).sum()} issued without reference and {len(err):,} verifiable. Radio tag only.')
        """))
