"""Geometric witnesses, range rejection and a static correlation experiment.
Synthetic unless an external source is explicitly named. Nothing here queries a tracker.
"""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import chi2, ncx2

from inertial import Filter, RANGE, ANCHORS, TAG, TIP, G, T, hat

DOC = Path(__file__).parent


def norm(x):
    return np.linalg.norm(x, axis=-1)


def opposite(rate, seconds, lever_mm):
    """A straight radio trajectory and two admissible rotations around the tag."""
    omega = np.deg2rad(float(rate))*np.array([-1., 1.])
    r = np.array([0., -lever_mm/1000, 0.])
    s = np.array([4.5 + .5*seconds, 5., 1.5])
    R = Rotation.from_euler('z', (omega*seconds)[:, None]).as_matrix()
    p = s - R@r
    u = R[..., 1]
    tip = p + R@TIP
    wall = tip + u*((10-tip[:, 1])/u[:, 1])[:, None]
    # Body acceleration of the IMU origin. Centripetal acceleration is the same
    # in both body frames. The bias has the opposite sign to each angular rate.
    acceleration = (R@r)*omega[:, None]**2
    force = (T(R)@(acceleration-G)[..., None])[..., 0]
    tag = p+R@r
    ranges = norm(tag[:, None]-ANCHORS)
    np.testing.assert_allclose(force[0], force[1], atol=1e-12, rtol=0)
    np.testing.assert_allclose(ranges[0], ranges[1], atol=1e-12, rtol=0)
    assert (omega + (-omega) == 0).all()
    gap = lambda a: float(1000*norm(a[0]-a[1]))
    return dict(seconds=seconds, rate_dps=rate, lever_mm=lever_mm,
                initial_dv_mm_s=2*abs(omega[0])*lever_mm, centre_mm=gap(p),
                tip_mm=gap(tip), wall_mm=gap(wall), yaw_deg=2*seconds*rate)


def intersect(origin, direction, normal, anchor):
    """Ray and surveyed finite wall. Use wall-local width and gravity height."""
    denom = direction@normal
    if abs(denom) < 1e-8:
        return 'parallel', None
    s = (anchor-origin)@normal/denom
    if s < 0:
        return 'behind', None
    q = origin + s*direction
    side = np.array([normal[1], -normal[0], 0.])
    if abs((q-anchor)@side) > 5+1e-9 or not 0 <= q[2] <= 3:
        return 'outside', None
    return 'inside', q


def incidence(angle, yaw_error, plane_error_mm, tilt, depth=5.):
    """Aim from the fixed centre. Surveyed plane rotates around a vertical line through X=5."""
    p = np.array([5., 10.-depth, 1.5])
    mid = np.array([5., 10., 1.5])
    axis = lambda a: np.array([np.sin(np.deg2rad(a)), np.cos(np.deg2rad(a)), 0.])
    u = axis(angle)
    w = axis(angle+yaw_error)
    true_status, q = intersect(p+.18*u, u, axis(0), mid)
    est_status, h = intersect(p+.18*w, w, axis(tilt), mid+[0., plane_error_mm/1000, 0.])
    d = None if q is None or h is None else 1000*norm(h-q)
    return dict(angle=angle, yaw_error=yaw_error, plane_mm=plane_error_mm, tilt_deg=tilt,
                depth_m=depth, true=true_status, reported=est_status, wall_mm=d,
                tip_mm=180*norm(u-w))


def axial(depth, offset, tilt, roll):
    """Cross-check the browser's normal-incidence circles against explicit 3D rays.
    depth in metres, lateral tip offset in mm, beam tilt and axial roll in degrees.
    """
    p = np.array([5., 10.-depth, 1.5])
    a = np.deg2rad(tilt)
    beam = np.array([np.sin(a), np.cos(a), 0.])
    t, q, u = [], [], []
    for angle in (0., roll):
        R = Rotation.from_rotvec([0., np.deg2rad(angle), 0.]).as_matrix()
        t.append(p + R@(TIP+[.001*offset, 0., 0.]))
        u.append(R@beam)
        status, hit = intersect(t[-1], u[-1], np.array([0., 1., 0.]), np.array([5., 10., 1.5]))
        assert status == 'inside'
        q.append(hit)
    lever = offset + (1000*depth - 180)*np.tan(a)
    chord = 2*abs(np.sin(np.deg2rad(roll)/2))
    theta = np.arctan2(norm(np.cross(*u)), u[0]@u[1])
    result = [1000*norm(t[1]-t[0]), 1000*norm(q[1]-q[0]), np.rad2deg(theta)]
    np.testing.assert_allclose(result, [offset*chord, abs(lever)*chord,
                               np.rad2deg(2*np.arcsin(abs(np.sin(a))*chord/2))], atol=5e-12, rtol=0)
    return dict(depth_m=depth, offset_mm=offset, tilt_deg=tilt, roll_deg=roll,
                tip_mm=result[0], wall_mm=result[1], direction_deg=result[2])


def masking(prior_mm, gate=3.):
    """Identical observations across all priors. Update sequentially from N1 to N9."""
    p = np.array([5., 5., 1.5])
    moved = p + [.42, 0., 0.]
    left = ANCHORS[:, 0] < 1.
    clean = norm(p+TAG-ANCHORS)
    observed = np.where(left, norm(moved+TAG-ANCHORS), clean)
    assert (observed[left] > clean[left]).all()
    start = p + [prior_mm/1000, 0., 0.]
    f = Filter(start, np.zeros(3), np.eye(3), np.zeros((1, 15)))
    all_ids = np.array([0])
    rows = []
    for j, a in enumerate(ANCHORS):
        v = f.p+f.R@TAG-a
        d = norm(v)
        H = np.zeros((1, 1, 15))
        H[:, 0, :3] = v/d[:, None]
        H[:, :, 6:9] = -H[:, :, :3]@f.R@hat(TAG)
        residual = (observed[j]-d[0])
        V = np.array([[RANGE**2]])
        sd = np.sqrt((H@f.P@T(H)+V)[0, 0, 0])
        keep = abs(residual) <= gate*sd
        if keep:
            f.correct(all_ids, H, np.array([[residual]]), V)
        rows.append([float(residual/sd), int(keep), int(left[j]), (observed[j]-clean[j])*1000])
    arr = np.array(rows)
    return dict(prior=prior_mm, gate=gate, nodes=arr.round(7).tolist(),
                biased_kept=int(arr[left, 1].sum()), clean_lost=int((1-arr[~left, 1]).sum()),
                after_mm=float((f.p[0, 0]-p[0])*1000))


def difference(shift_mm):
    """An apparent translation produced by nonnegative path delays.
    This example assumes ideal synchronization, one common instant and a noiseless measurement.
    """
    tag = np.array([5., 5., 1.5])
    d = norm(tag-ANCHORS[:8])
    shifted = norm(tag+[shift_mm/1000, 0., 0.]-ANCHORS[:8])
    bias = (shifted-d)-(shifted-d).min()
    diff = lambda x: np.roll(x, -1)-x
    fake = diff(d+bias)
    np.testing.assert_allclose(fake, diff(shifted), atol=1e-12, rtol=0)
    assert abs(fake.sum()) < 1e-12 and (bias >= 0).all()
    return dict(shift_mm=shift_mm, delays_mm=(1000*bias).round(6).tolist(),
                errors_mm=(1000*(fake-diff(d))).round(6).tolist(), closure_mm=float(1000*abs(fake.sum())))


def dependence():
    """Serial and shared Gaussian components. CI here means equal weights and equal marginal covariance."""
    N, sigma = 8192, 8.
    rng = np.random.default_rng(206173)
    base, private, independent = [rng.normal(size=(i, N, 3)) for i in (1, 1, 60)]
    limit = chi2.ppf(.95, 3)
    rows = []
    for key, rho, common, shift in [('iid', 0., 0., 0.), ('serial', .9, 0., 0.),
                                    ('shared', .9, .6, 0.), ('copies', 1., 1., 0.),
                                    ('offset', .9, .6, 30.)]:
        seq = independent.copy()
        for i in range(1, 60):
            seq[i] = rho*seq[i-1] + np.sqrt(1-rho*rho)*independent[i]
        reports = sigma*(np.sqrt(common)*base + np.sqrt(1-common)*np.concatenate([private, seq]))
        reports[1:, :, 0] += shift
        for n in (1, 2, 4, 8, 16, 32, 60):
            C = np.eye(n+1)
            C[1:, 1:] = rho**np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
            C = common + (1-common)*C
            flat = np.ones(n+1)/(n+1)
            joint = flat if common == 1 else np.linalg.solve(C, np.ones(n+1))
            joint = joint/joint.sum()
            for method, w, variance in [('naive', flat, 1/(n+1)), ('ci', flat, 1.),
                                        ('joint', joint, joint@C@joint)]:
                xyz = np.tensordot(w, reports[:n+1], axes=(0, 0))
                err = norm(xyz)
                nees = (err/sigma)**2/variance
                actual = w@C@w
                systematic = float(shift*w[1:].sum())
                ncp = systematic**2/(actual*sigma**2)
                coverage = float(ncx2.cdf(limit*variance/actual, 3, ncp))
                expected = (3+ncp)*actual/variance
                assert abs(nees.mean()-expected) < .06*expected
                assert abs(np.mean(nees <= limit)-coverage) < .025
                rows.append(dict(case=key, n=n, method=method, rho=rho, shared=common, bias_mm=shift,
                                 assumed_mm=sigma*np.sqrt(variance), actual_mm=sigma*np.sqrt(actual),
                                 mean_mm=systematic, p95_mm=np.percentile(err, 95),
                                 root_q95_squared_mm=np.sqrt(np.quantile(err*err, .95)),
                                 within20=np.mean(err <= 20),
                                 empirical=np.mean(nees <= limit), analytic=coverage, nees=nees.mean()))
    return rows


def policy():
    """A synthetic ingestion rule. Times are absolute ms on one aligned clock.
    Values are illustrative receiver states, never observed driver outputs.
    """
    examples = [
        ('future_display', 'tracked', 'tracked', 120, None),
        ('held_p', 'held', 'tracked', 120, None),
        ('inertial_q_only', 'invalid', 'tracked', 120, None),
        ('qualified', 'tracked', 'tracked', None, 95),
        ('late', 'tracked', 'tracked', None, 79),
        ('aggregate_pose', 'unknown', 'unknown', 120, None)]
    out = []
    for case, p, q, query, capture in examples:
        qualified = capture is not None  # Raw examples alone meet all calibration and source conditions.
        for deadline in range(95, 146):
            delivered = deadline >= 100
            age = deadline-capture if delivered and qualified else None
            eligible = age is not None and 0 <= age <= 30 and p == q == 'tracked'
            out.append(dict(case=case, requested_ms=query, capture_ms=capture, receipt_ms=100,
                            decision_ms=deadline, delivered=int(delivered), position=p, orientation=q,
                            calibrated_unique_independent=int(qualified), optical_age_ms=age,
                            independent_update=int(eligible)))
    assert sum(r['independent_update'] for r in out) == 26 + 10
    assert [r['independent_update'] for r in out if r['decision_ms'] == 110] == [0, 0, 0, 1, 0, 0]
    return out


def run():
    pairs = [opposite(w, i/10, l) for l in (0, 80) for w in (.1, .5, 1.) for i in range(21)]
    twin = opposite(.5, 2., 80)
    np.testing.assert_allclose(twin['wall_mm'], 10000*np.tan(np.deg2rad(1)), atol=1e-9)
    angles = [incidence(a, .2, e, tilt, depth) for a in (0, 30, 44, 45, 70, 85, 90, 100)
              for e, tilt in ((0, 0), (10, 0), (0, .2)) for depth in (5., .5)]
    assert incidence(90, 0, 0, 0)['true'] == 'parallel'
    assert incidence(100, 0, 0, 0)['true'] == 'behind'
    assert incidence(46, 0, 0, 0)['true'] == 'outside'
    assert incidence(45, .2, 0, 0)['reported'] == 'outside'
    spin = [axial(d, r, t, a) for d in (5., .5) for r,t in
            [(0., 0.), (12., 0.), (0., .3), (12., .3), (12., -.3)] for a in range(0, 361, 5)]
    gates = [masking(p, g) for g in (2., 3., 5.) for p in range(0, 601, 10)]
    assert masking(0)['biased_kept'] == 0 and masking(420)['biased_kept'] == 4
    assert masking(420)['clean_lost'] == 4
    cycles = [difference(p) for p in range(-500, 501, 10)]
    correlations = dependence()
    states = policy()
    for name, data in [('pose-policy', states), ('opposite', pairs), ('incidence', angles),
                       ('axial', spin), ('dependence', correlations)]:
        with (DOC/(name+'.csv')).open('w', newline='') as file:
            w = csv.DictWriter(file, fieldnames=data[0], lineterminator='\n')
            w.writeheader()
            for row in data:
                w.writerow({k: round(float(v), 9) if isinstance(v, (float, np.floating)) else v
                            for k, v in row.items()})
    doc = dict(policy=states, twin=twin, angles=angles, gates=gates, cycles=cycles, dependence=correlations)
    (DOC/'boundaries.json').write_text(json.dumps(doc, separators=(',', ':'), allow_nan=False)+'\n')
    print(twin, incidence(0, .2, 0., 0.))
    print('Accepted biased paths at a 420 mm prior error', masking(420)['biased_kept'])
    for row in correlations:
        if row['n'] == 60 and row['case'] in ('shared', 'offset'):
            print(row['case'], row['method'], row['empirical'], row['analytic'])


if __name__ == '__main__':
    run()
