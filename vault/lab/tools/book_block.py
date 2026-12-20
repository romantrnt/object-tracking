from workbooks import chapter,md,py
def chapters():
    yield chapter(25,'Block','One more reference',
        'Does a moving reference help a room-tracked object during two seconds without direct optical updates? All component noise levels and timings are synthetic. The primary design keeps the room reference.',
        py("""
        where = run/'block'
        v = pd.read_csv(where/'summary.csv').set_index('case')
        t = pd.read_csv(where/'trials.csv')
        keys = ['room','registered_axis','registered_pose','position_only','axis_slip','direct_pose']
        assert (v.invalid==0).all()
        assert (t.groupby('case').size()==64).all()
        print('Paired blackout trials', len(t), ' / 64 draws per design')
        figure('block-effect')
        display(v.loc[keys,['peak_direction_deg','end_bias_dps','rate_rms_dps','peak_tip_mm','peak_wall_mm','pass_tip_mm']].round(4))
        """),
        md(r"""### Which measurements belong to the room?
        Reconstruct a joint observation from the two captured factors. Positions are in metres. The block attitude error rotates the relative position as well as the direction. Estimate the resulting covariance from a separate perturbation cloud."""),
        py("""
        from scipy.spatial.transform import Rotation as R
        obs = np.load(where/'registered_pose-log.npz')
        b,a = obs['block_r'],obs['local_r']
        u,z = obs['block_p'],obs['local_p']
        np.testing.assert_allclose(obs['observed_p'],u+np.einsum('...ij,...j->...i',b,z),atol=1e-12)
        np.testing.assert_allclose(obs['observed_r'],b@a,atol=1e-12)
        ix = (19,3)
        delta = np.random.default_rng(19511).normal(size=(100000,12))*obs['noise_sd']
        B = R.from_matrix(b[ix])*R.from_rotvec(delta[:,3:6])
        H = R.from_matrix(a[ix])*R.from_rotvec(delta[:,9:12])
        dq = R.from_matrix(obs['observed_r'][ix]).inv() * B * H
        dp = u[ix]+delta[:,:3]+B.apply(z[ix]+delta[:,6:9])-obs['observed_p'][ix]
        C = np.cov(np.c_[dp,dq.as_rotvec()].T)
        A = obs['R'][ix]
        scale = np.sqrt(np.diag(A))
        e = np.max(abs(C-A)/np.outer(scale,scale))
        assert e < .02 and np.max(abs(A[:3,3:])) > 0
        print(f'Maximum normalized covariance discrepancy = {e:.5f}')
        figure('moving-reference')
        """),
        md(r"""### A second coordinate system does not fix the first one
        Apply the same rigid translation to the block and the hand. Preserve every local measurement and recompute the wall from the pose. The target remains on the fixed wall. This counterexample deliberately excludes room ranges and all absolute priors."""),
        py("""
        y = np.load(where/'truth.npz')
        idx = obs['tick']
        block,hand = y['block_p'][idx],y['p'][idx]
        shift = np.array([.150,0.,0.])
        def rel(x,z):
            return np.einsum('tji,tj->ti',y['block_r'][idx],x-z)
        np.testing.assert_allclose(rel(hand,block),rel(hand+shift,block+shift),atol=1e-12)
        axis = y['r'][idx,:,1]
        def intercept(x):
            tip = x+.18*axis
            return tip+axis*((10-tip[:,1])/axis[:,1])[:,None]
        q0,q1 = intercept(hand),intercept(hand+shift)
        assert (q0>0).all() and (q1[:,0]<10).all() and (q1[:,2]<3).all()
        np.testing.assert_allclose(np.linalg.norm(q1-q0,axis=1),.150,atol=1e-12)
        print('All 50 relative poses unchanged. Wall-hit separation = 150 mm.')
        """),
        md('### Losing both room views\n\nThe last pre-gap attitudes are priors. Both gyroscopes now drift. Compare 21-state propagation against the original filter before studying the precision assigned to the block.'),
        py("""
        c = np.load(where/'coast.npz')
        logs = np.load(where/'errors.npz')
        for key,ref in [('no_link','room'),('known_pose','registered_axis')]:
            for j,field in enumerate(['direction_deg','wall_mm','tip_mm','bias_dps','angle_deg']):
                np.testing.assert_allclose(c[key][...,j],logs[ref+'_'+field],atol=1e-8,rtol=0)
        contrasts = pd.read_csv(where/'coast-contrasts.csv')
        display(contrasts.query('case in ["coast","loose","optimistic"] and metric=="peak_wall_mm"').round(4))
        figure('coast')
        """),
        md('### Paired inference\n\nResample independent noise sequences. Within a trial, all 200 requested instants share an evolving state.'),
        py("""
        x = t.pivot(index='draw',columns='case',values='peak_wall_mm')
        delta = x.registered_axis-x.room
        ix = np.random.default_rng(192746).integers(0,len(x),size=(20000,len(x)))
        ci = np.percentile(np.median(delta.values[ix],axis=1),[2.5,97.5])
        print(f'Paired difference {delta.median():.2f} mm, interval {ci.round(2)}, improved {sum(delta<0)} of 64')
        assert np.array_equal(x.room,x.pose_common)
        assert np.median(x.direct_pose) < np.median(x.registered_pose)
        """))
