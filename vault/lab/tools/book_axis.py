from workbooks import chapter,md,py

def chapters():
    yield chapter(26,'Axis','Does a ray need axial roll?',
        'Compare a centred beam with a displaced tip or tilted emitter. The entire study is synthetic. The magnet is an ideal dipole and the wrist reference does not enter the room transform.',
        py("""
        where = run/'axis'
        table = pd.read_csv(where/'roll.csv')
        print(len(table), 'candidate intersections, including invalid directions')
        display(pd.crosstab(table.zero_roll,table.status))
        figure('axial-roll')
        """),
        md(r"""### Check the front view independently
        Spin a tool around its +Y axis. Let $e$ denote the transverse tip offset, $\beta$ the fixed angle from the body axis, and $d$ the distance from the pivot to the plane. At normal incidence the wall impact describes a circle of signed radius $e + (d - 180)\tan\beta$ in millimetres. A half turn exchanges antipodes. The tip has radius $e$ even when the beam is tilted."""),
        py("""
        q = table[table.incidence_deg==0].copy()
        chord = 2*np.sin(np.deg2rad(q.roll_deg)/2)
        r = q.tip_offset_mm + (1000*q.depth_m-180)*np.tan(np.deg2rad(q.axis_tilt_deg))
        np.testing.assert_allclose(q.tip_mm,abs(chord*q.tip_offset_mm),atol=1e-7)
        np.testing.assert_allclose(q.wall_mm,abs(chord*r),atol=1e-7)
        display(q.query('roll_deg==180 and depth_m==5').set_index('case')[['tip_mm','beam_deg','wall_mm']].round(3))
        threshold_deg = np.rad2deg(np.arctan(25/4820))
        print(f'Maximum cant to keep the diameter at or below 50 mm, zero offset  {threshold_deg:.4f}°')
        """),
        md(r"""### Does another channel identify the correct end?
        A single signed magnetic axis leaves one rotation unseen. For an unsigned sensor, reversing the axis also leaves the channel magnitudes unchanged. Additional distinguishable axes can improve the rank of the local derivative while admitting a separate, distant solution."""),
        py("""
        data = pd.read_csv(where/'channels.csv')
        assert (data.query('axes==1')['rank']==5).all()
        two = data.query('axes==2 and rectified')
        assert (two['rank']==6).all() and (two.reversal_distance==0).all()
        display(data.query('range_mm==123')[['axes','rectified','rank','roll_column_norm','half_turn_distance','reversal_distance']].round(5))
        """),
        md("""### Choose the consumed output
        A signed direction and known origin suffice for an on-axis ray. Require full rotation for a directional brush and externally resolve the front and back. Never infer a direction sign from a local rank test. The selected 50 mm threshold is a sensitivity diagnostic, separate from the 20 mm tip target."""))
