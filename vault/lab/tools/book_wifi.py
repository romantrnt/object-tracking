"""Independent re-scoring from raw and derived files, with explicit temporal controls."""
from workbooks import md,py,chapter
def chapters():
    yield chapter(29,'Channel','Can one quiet interval transfer?',
    'Recorded ESP32-S3, Strohmayer and Kampel, doi:10.5281/zenodo.13950918, CC BY 4.0. Keep every score fixed. Change only the threshold after exchanging directional antennas on the obstructed office path.',
    py("""
    radio = run / 'wifi'
    decisions = pd.read_csv(radio / 'decisions.csv')
    subset = decisions.query("train == 'NB' and group == 'NP' and width_s == 1")
    cuts = pd.read_csv(radio / 'air-calibration.csv').query("train == 'NB' and target == 'NP'")
    assert subset.available.all() and len(subset) == 741
    still = subset.category.eq(0)
    rows = []
    for r in cuts.itertuples():
        flag = subset[r.method + '_raw'] > r.threshold
        fp, tp = (flag & still).sum(), (flag & ~still).sum()
        assert (fp, tp) == (r.fp, r.tp)
        rows.append((r.method, r.condition, r.n_cal, fp, tp))
    display(pd.DataFrame(rows, columns=['Rule', 'Threshold', 'Local seconds', 'False / 242', 'Found / 499']))
    print('741 decisions checked against independent counts')
    figure('air-thresholds')
    """),
    md('### Where does the calibration come from?\n\nFit the source classifier again on the early 55% of each source file. Only the first 120 empty target slots enter the local threshold. Discard gaps and use the higher order statistic. The remaining suffix is disjoint.'),
    py("""
    from air import tree, split, FEATURES
    allrows = pd.read_csv(radio / 'features.csv').query('width_s == 1')
    early, late = split(allrows)
    source = early[early.group == 'NB']
    calibrate = early.query("group == 'NP' & category == 0 & block < 120")
    assert set(calibrate.index).isdisjoint(late.index)
    fit = tree().fit(source[FEATURES], source.category.gt(0).astype(int))
    threshold = np.quantile(fit.predict_proba(calibrate[FEATURES])[:, 1], .99, method='higher')
    saved = cuts.query("method == 'tree' & condition == 'local'").threshold.iloc[0]
    np.testing.assert_allclose(threshold, saved, atol=1e-9)
    print('Known empty samples', len(calibrate), ' /  local cut', round(threshold, 6))
    """),
    md('The amplitude ratio without target calibration beats the adapted tree on this particular link. Average over all 12 directed changes as well. Empty recordings lack a still person.'),
    py("""
    q = pd.read_csv(radio / 'air-calibration.csv')
    assert q.groupby(['condition','method']).size().eq(12).all()
    display((100*q.groupby(['method','condition'])[['fpr','recall']].mean()).round(2))
    """))
    yield chapter(30,'Transfer','Hold out the room and the person',
    'ESP-Fi HAR, coded activities, no empty-room class. Separate repeated trials, unseen sites, unseen people and both. Raw ESP32-C3 packet records accompany the published feature matrices.',
    py("""
    radio = run / 'wifi'
    ledger = pd.read_csv(radio / 'transfer-decisions.csv')
    assert ledger.groupby(['split','model']).case.nunique().eq(2236).all()
    assert ledger.prediction.eq(ledger.code).equals(ledger.hit)
    scores = ledger.groupby(['split', 'model']).hit.mean().unstack()
    display((100*scores).round(2))
    figure('air-trials')
    """),
    md('### A paired resample of sites and people\n\nThe 32 cells are crossed by site and person. Resample whole site rows and whole person columns for both models together. These percentiles condition on trained predictions. They do not describe an independent fifth building.'),
    py("""
    x = ledger.query("split == 'joint'").pivot_table(index=['site','person'], columns='model', values='hit', aggfunc='mean')
    cells = (x.change-x.level).unstack().values
    assert cells.shape == (4, 8) and np.isfinite(cells).all()
    rng = np.random.default_rng(12701)
    a = rng.integers(0,4,(10000,4,1))
    b = rng.integers(0,8,(10000,1,8))
    gain = cells[a,b].mean((1,2))
    print('Difference in accuracy by cell (percentage points)', round(100*cells.mean(), 2))
    print('Central 95% conditional interval', np.round(100*np.quantile(gain,[.025,.975]), 2))
    """),
    py("""
    audit = pd.read_csv(radio / 'c3-audit.csv')
    repeated = audit.n-audit.unique
    assert (repeated == audit.duplicate_packets).all() and audit.suffix.all()
    print('Rows repeated', repeated.sum(), ' /  affected clips', (repeated>0).sum())
    controls = pd.read_csv(radio / 'c3-sensitivity.csv')
    display(controls.groupby('condition').correct.agg(['size','mean']))
    """),
    md('Only the codes are used where README and folder semantics disagree. Held-out trials in one lab and transfer of a motion threshold between chip families are different tests.'))
    yield chapter(31,'Cue','An exact loss signal and a late mistake',
    'Synthetic 15-state replay with delayed measurements. Give the consumer the exact optical blackout bit. Which of its wrong published poses does the bit suppress? No Wi-Fi data are paired here.',
    py("""
    z = np.load(run / 'wifi/cue.npz')
    t, q, age, lost = [z['biased_'+key] for key in ['t','quality','age','blocked']]
    wrong = (z['biased_centre']>20) | (z['biased_tip']>20) | (z['biased_forecast']>50)
    base = (q<=20) & ((age<=80) & (t>=60))[:,None]
    ideal = base & ~lost[:,None]
    bad = lambda mask: int((mask & wrong).sum())
    assert (base.sum(), ideal.sum(), bad(base), bad(ideal)) == (7072,6848,88,88)
    print('All 88 failures pass the ideal veto. Good outputs suppressed', (base & ~ideal).sum())
    figure('recovery-cue')
    """),
    md('### Move suppression to re-entry\n\nDetect stale-to-fresh transitions using the elapsed time since the last optical capture. Wait a fixed number of output ticks on recovery. The acquisition bit and true pose are excluded from this calculation.'),
    py("""
    fresh = age <= 80
    returns = fresh & ~np.r_[False, fresh[:-1]]
    returns[np.flatnonzero(returns)[0]] = False
    since = t-np.maximum.accumulate(np.where(returns,t,-100000))
    for ms in [0,70,90]:
        policy = base & (since>=ms)[:,None]
        print(ms, 'ms, published', policy.sum(), 'wrong', bad(policy))
        if ms==70:
            np.testing.assert_array_equal(policy.sum(0), ideal.sum(0))
            assert bad(policy)==1
    """),
    py("""
    stress = pd.read_csv(run / 'wifi/return-cue.csv')
    display(stress.query("method == 'hold90' and mode in ('biased','gate')")[['case','mode','requested','sent','valid_bad','bad_trials']])
    """),
    md('The fixed hold was selected on the original trajectory. Stress cases expose its limits. A real sensing cue would need incremental value against the gated filter and a time-shuffled control on synchronized recordings.'))

    yield chapter(32,'Presence','Can a clock classify the room?',
    'Dubal and Vispute, doi:10.17632/zycty7ksky.1, CC BY 4.0. Fit a deliberate schedule shortcut. Inspect how often change-based decisions actually mark an empty second.',
    py("""
    from sklearn.tree import DecisionTreeClassifier
    from presence import load
    radio = run / 'wifi'
    f, vectors = load()
    assert vectors.shape == (17008,384)
    groups = pd.read_csv(radio / 'presence-bins.csv')
    assert groups.ready.all() and len(groups)==994
    judged = groups[groups.label.isin(['empty','present','moving']) & (groups.session<3)]
    for k in [1,2]:
        a,b = judged[judged.session==k], judged[judged.session!=k]
        tree = DecisionTreeClassifier(random_state=12701).fit(a[['second']],a.label)
        assert (tree.predict(b[['second']])==b.label).all()
        print('Clock alone, test session', 3-k, 'correct',len(b),'of',len(b))
    figure('presence-time')
    """),
    py("""
    d = pd.read_csv(radio / 'presence-decisions.csv')
    x = d.query("method=='dynamics' and session!=3").copy()
    x['occupied'] = x.pred.ne('empty')
    display(x.groupby(['session','label']).occupied.agg(['size','sum','mean']))
    print('False occupied seconds', x.loc[x.label=='empty','occupied'].sum())
    assert len(judged)==len(x)==826
    """),
    md('A clock-based rule has no operational validity in a room with unscheduled activity. The third short recording contributes only negatives. Never infer precision on another room from repeated protocol timing.'))
    yield chapter(33,'Prism','Scoring a passive point twice',
    'ESPARGOS-0007 V1, Euchner et al., doi:10.18419/DARUS-4973, CC BY 4.0. Rebuild the four published distance summaries independently from the released 33,011 packet coordinates. Keep the estimated position unchanged and move the reference instant.',
    py("""
    data = run / 'passive'
    p = pd.read_csv(data / 'walk-packets.csv')
    fit = pd.read_csv(data / 'paper-track.csv')
    xyz = p[['x','y','z']].values
    ia, ib = fit['first'].values, fit.stop.values
    assert ia[0]==0 and ib[-1]==len(p)==33011
    np.testing.assert_array_equal(ia[1:],ib[:-1])
    target = np.stack([xyz[a:b,:2].mean(0) for a,b in zip(ia,ib)])
    estimate = fit[['published_model_x','published_model_y']].values
    distance = np.linalg.norm(target-estimate, axis=1)
    latest = np.linalg.norm(xyz[ib-1,:2]-estimate, axis=1)
    def stats(y):
        return [y.mean(), np.sqrt(np.mean(y*y)), np.median(y), np.quantile(y,.95), y.max()]
    np.testing.assert_allclose(stats(distance)[:4],[.322,.499,.227,.775],atol=.0005,rtol=0)
    print('556 windows checked. Optical prism, known height, XY in metres.')
    display(pd.DataFrame([stats(distance),stats(latest)], index=['Mean','Last'],columns=['Mean distance','RMS','Median','P95','Max']).round(5))
    figure('passive-peak')
    """),
    md('### Re-read a complete cluster from the original binary file\n\nCheck both CRCs, tensor type and transmitter membership. This reads only as far as the largest-error group. Rebuild the array likelihood from the saved roots. No whole-file training is needed for this check.'),
    py("""
    import itertools
    from passive import packets, steering, observed
    k = distance.argmax()
    actual = list(itertools.islice(packets('walk'), int(ia[k]), int(ib[k])))
    assert {t[1] for t in actual}=={0,1,2,3} and actual[0][4].shape==(4,2,4,53)
    np.testing.assert_allclose(np.mean([a[2][:2] for a in actual],0), target[k],atol=1e-9)
    row = fit.loc[k]
    roots = np.array([row[n+'_radius']*np.exp(1j*row[n+'_phase']) for n in ['north','west','south','east']])
    points = np.c_[np.stack([target[k],estimate[k]]),np.full(2,xyz[:,2].mean())]
    scores = (steering(points)*observed(roots)).sum((1,2))
    assert scores[1]>scores[0]
    print('Worst group', k, ' /  reference and estimate log scores up to a common constant', scores.round(3))
    """),
    md('The full pass fits two clutter modes per transmitter over the whole walk. Compare separate, past-only backgrounds before reading this as a live position.'))
    yield chapter(34,'Empty','A coordinate without a target',
    'The same passive receiver, with a held-out quiet interval and a slow reflecting robot. Test what one second of radio variation says about movement and occupancy.',
    py("""
    data = run / 'passive'
    d = pd.read_csv(data / 'quiet-slots.csv')
    tail = d.query("key=='empty' and split=='test'")
    assert len(tail)==2605 and tail[['ungated_x','ungated_y']].notna().all().all()
    c = d.query("split=='threshold' and eligible")
    cut = np.quantile(c.decorrelation,.99,method='higher')
    out = []
    for k,g in d.query("split=='test'").groupby('key'):
        pos = (g.decorrelation>cut)&g.eligible
        assert (pos==g.decorrelation_alarm).all()
        out.append([k,len(g),g.eligible.sum(),pos.sum(),(pos&pos.shift(fill_value=False)).sum()])
    print('2605 empty positions. Recheck the null class before localization.')
    display(pd.DataFrame(out,columns=['Recording','Time (s)','Eligible','One','Two in a row']))
    figure('passive-empty')
    """),
    md('### Same 500 end times, same sixty seconds for calibration\n\nCompare first-minute and rolling estimators against two quiet references and two other walks. No reference XY was used to fit the background. The acquisition times differ.'),
    py("""
    q = pd.read_csv(data / 'background-tracks.csv').pivot(index='sec',columns='tag',values='err')
    assert q.shape==(500,6) and q.notna().all().all()
    display(q.quantile([.5,.95,1]).T.round(3))
    figure('passive-background')
    """),
    md('Use the passive Rerun file to compare coordinates and acquisition ages on the same clock. A disturbance neither identifies the held object nor locates its beam.'))
    yield chapter(35,'Landmarks','Turning a tool without moving the joints',
    'Synthetic geometry only. Use the published MIT SemPose-Fi scoring implementation on a controlled 17-point skeleton. Test whether joint accuracy implies a valid wall hit.',
    py("""
    from sem_metrics import calculate_error
    landmarks = np.load(run / 'wifi/landmarks.npz')
    x,y = landmarks['controls'],landmarks['reference']
    u = pd.read_csv(run / 'wifi/keypoint-control.csv')
    before, after, _, _ = calculate_error(x, np.repeat(y[None],len(x),axis=0), align=False)
    np.testing.assert_allclose(np.asarray(before).ravel()*1000, u.mpjpe_mm, atol=1e-7)
    np.testing.assert_allclose(np.asarray(after).ravel()*1000, u.pa_mpjpe_mm, atol=1e-7)
    yaw = np.deg2rad(u.yaw_deg.values)
    wall = u.wrist_shift_mm.values+5000*np.tan(yaw)
    np.testing.assert_allclose(wall,u.wall_mm,atol=1e-7)
    display(u.round(4))
    """),
    md('### Keep beam direction separate\n\nAn axial twist leaves a coaxial beam invariant. A yaw about the vertical axis changes the hit. Assume 5 m perpendicular distance and rotate the beam while holding the wrist at the same point.'),
    py("""
    for yaw_deg in [.2,.5,1.,2.]:
        a = np.deg2rad(yaw_deg)
        tip = 360*np.sin(a/2)
        print(f'{yaw_deg:>3.1f}°   /   endpoint shift {tip:.3f} mm   /   wall {5000*np.tan(a):.3f} mm')
    """),
    md('No network or patient measurements were used. The zero pose-error example is a counterexample to a metric implication. It is not a claim about how a trained system behaves.'))
