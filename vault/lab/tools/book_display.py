from workbooks import chapter,md,py
def chapters():
    yield chapter(15,'Display','The frame that actually reaches the wall',
        'Read the example OSC bytes, verify the segment boundaries and independently evaluate the one-sided quadratic extrapolation. No network service or projector is required.',
        py("""
        from struct import unpack_from
        sample=(run/'output/example.osc').read_bytes()
        assert len(sample)==88 and sample[:16].rstrip(bytes([0]))==b'/object/1/pose'
        types=sample[16:32].rstrip(bytes([0])).decode()
        assert types==',iii'+'f'*7+'iiif'
        print(types, unpack_from('>iii7fiiif',sample,32))
        t=pd.read_csv(run/'output/receiver.csv')
        curves=pd.read_csv(run/'output/curves.csv')
        assert len(curves)==(t.segment>0).sum()-t.segment.max()
        s=t.set_index('index').segment
        assert ((s.loc[curves.from_tick].values==s.loc[curves.to_tick].values)&(curves.to_tick==curves.from_tick+1)).all()
        display(t[t.event=='start'][['time_ms','stroke','segment','wall_x_m','wall_z_m']])
        figure('stroke')
        """),
        md('### Verify a causal forecast without future input\n\nThe selected model fits 17 consecutive hits ending at the publication time. Its value at +30 ms can be recovered by a separate least-squares fit. Use only visible draw 0 for this independent arithmetic check.'),
        py("""
        f=pd.read_csv(run/'chain/visible.csv')
        y=f[['wall_m_u','wall_m_v']].values
        chosen=np.load(run/'output/endpoint.npz')
        ref=chosen['reference_chosen'][:,0]
        x=np.arange(-16.,1)*.01
        X=np.c_[np.ones(17),x,x*x]
        query=np.array([1.,.03,.03**2])
        z=np.array([query@np.linalg.lstsq(X,y[j-16:j+1],rcond=None)[0] for j in range(16,len(y))])
        np.testing.assert_allclose(z,ref[16:],atol=1e-11,rtol=0)
        print('Verified',len(z),'endpoint forecasts')
        figure('endpoint')
        """),
        md('### Check the holdout without retuning\n\nCompute per-draw P95 first, then the median across draws. The faster route uses a new set of sensor errors. The other controls reuse one trajectory and the original draw IDs.'),
        py("""
        table=pd.read_csv(run/'output/endpoint.csv')
        for group,select in [('reference',np.arange(16,32)),('faster',np.arange(32))]:
            Y=chosen[group+'_chosen'][49:,select]
            T=chosen[group+'_truth'][49:,None]
            p=np.percentile(np.linalg.norm(Y-T,axis=2)*1000,95,axis=0)
            checks=table.query('series==@group and method=="extrapolate" and samples==17 and draw in @select')
            np.testing.assert_allclose(p,checks.sort_values('draw').p95_mm,atol=1e-9)
            print(group,round(np.median(p),4),'mm')
        display(pd.read_csv(run/'output/endpoint-summary.csv').query('method=="predict" or (method=="extrapolate" and samples==17)'))
        """),
        md('For the biased radio diagnostic every paired P95 worsened while the second difference fell. The rendering rule must preserve invalidity. A smooth curve alone cannot authorize a stroke.'))
