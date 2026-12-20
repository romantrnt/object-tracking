from workbooks import chapter,md,py
def chapters():
    yield chapter(20,'Radio','What a radio quality score leaves out',
        'What does a high score mean for a stationary radio tag? Reconstruct the denominator from [A. Moragrega, 2022, v2](https://doi.org/10.5281/zenodo.5996710), CC BY 4.0. New analysis of measurements from a single laboratory.',
        md('### From one distance per row to one position per event\n\nThe raw files repeat positions over neighbouring anchors. The first reader grouped ordered neighbour numbers. Use a separate archive reader and time keys here. The workbook gives FLOOR7 in metres and a tripod height of 1.673 m.'),
        py("""
        import csv, subprocess
        tag = np.array([3.277, 4.2934, 1.673])
        folder = project/'library/datasets/UWB-5996710'
        events = {}
        rows = 0
        for f in sorted(folder.glob('*.rar')):
            data = subprocess.check_output(['unrar','p','-inul',str(f)],timeout=10)
            for r in csv.reader(data.decode().splitlines()):
                if not r: continue
                rows += 1
                k = (f.name, r[0], r[1])
                value = (int(r[3]), r[7], r[8], r[9], r[10])
                assert events.setdefault(k,value) == value
        s = pd.DataFrame([(*key,*v) for key,v in events.items()],
                         columns=['file','date','time','valid','x','y','z','q'])
        s['setup'] = s.file.str.extract('Scenario([A-D][1-4]?)',expand=False)
        assert s.setup.notna().all() and (rows,len(s),s.valid.sum()) == (361248,95915,89823)
        s.loc[s.valid==0,['x','y','z','q']] = np.nan
        dx = 1000*(s[['x','y','z']].astype(float).to_numpy()-tag)
        s['q'] = pd.to_numeric(s.q,errors='coerce')
        s['xy'] = np.hypot(dx[:,0],dx[:,1])
        s['xyz'] = np.hypot(s.xy,dx[:,2])
        print(f'{rows:,} rows → {len(s):,} events, {s.valid.sum():,} estimates')
        """),
        md('### Distinguish conditional error and opportunity\n\nA missing coordinate cannot meet the threshold. The denominator counts logged events. It cannot measure wall-clock coverage.'),
        py("""
        summary = s.assign(planar=s.xy<=20, spatial=s.xyz<=20).groupby('setup').agg(
            events=('file','size'), available=('valid','mean'),
            xy_mm=('xy','median'), xyz_mm=('xyz','median'),
            planar20=('planar','mean'), spatial20=('spatial','mean'))
        saved = pd.read_csv(run/'radio-data/by-setup.csv').set_index('scenario')
        np.testing.assert_allclose(summary[['xy_mm','xyz_mm']],saved.loc[summary.index,['xy_mm','xyz_mm']])
        display(summary.round(4))
        figure('radio-quality')
        """),
        md('### A falsifiable threshold\n\nTry changing the threshold. Check which geometries the rule selects before interpreting a pooled rate.'),
        py("""
        high = s.query('q >= 90')
        assert len(high)==19465 and high.xy.min()>20
        display(high.groupby('setup').agg(events=('file','size'), median_mm=('xy','median'),
                                        minimum_mm=('xy','min'), below100=('xy',lambda z:(z<=100).mean())))
        print('Valid coordinates without a score', ((s.valid==1)&s.q.isna()).sum())
        figure('radio-layout')
        """),
        md('The source checked horizontal positioning when setting up the reference condition. A 3D comparison adds the listed tripod height and assumes matching coordinate frames. No transfer to a moving hand, another algorithm or a new room is implied.'))
