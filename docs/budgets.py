"""Matched pose budgets in the existing 15-state filter.
Zero delay and no radio isolate the timing and dependence of two synthetic pose streams.
"""
from pathlib import Path
import csv
import json

import numpy as np
from scipy.stats import chi2

from chain import movement, hit, HPOSE, START, END, LAST
from inertial import Filter, INITIAL, ACC, GYR, BAW, BGW, DT, exp, log, T

DOC = Path(__file__).parent
N = 64
SIGMA = np.repeat([.004, np.deg2rad(.18)], 3)
CASES = ('one25', 'one50', 'pair25', 'relabeled', 'rho_naive', 'rho_joint',
         'common_bias', 'same_loss', 'staggered', 'blind', 'reassign', 'copies')


def inputs():
    p, r, v, f, w = movement()
    z = np.stack([np.random.default_rng(s).normal(size=(LAST+1, 33))
                  for s in np.random.SeedSequence(29643).spawn(N)], axis=1)
    init = z[0, :, :15]*INITIAL
    ba = init[:, 9:12] + np.cumsum(z[:, :, 6:9]*(np.arange(LAST+1)>0)[:, None, None], axis=0)*BAW*np.sqrt(DT)
    bg = init[:, 12:15] + np.cumsum(z[:, :, 9:12]*(np.arange(LAST+1)>0)[:, None, None], axis=0)*BGW*np.sqrt(DT)
    am = f[:LAST, None] + ba[:-1] + ACC*z[1:, :, :3]
    wm = w[:LAST, None] + bg[:-1] + GYR*z[1:, :, 3:6]
    A, B = np.random.default_rng(29644).normal(size=(2, LAST+1, N, 6))
    return p, r, v, ba, bg, am, wm, init, A, B


def events(mode, t):
    """Return (physical source, noise stream, index) for each observation."""
    if t < START:
        return [(0, 0, t)] if t%2 == 0 else []
    if mode == 'one50' and t%2 == 0:
        return [(0, 1, t-2)] if (t-START)%4 else [(0, 0, t)]
    if mode == 'blind' or (t-START)%4:
        return []
    if mode == 'one25':
        return [(0, 0, t)]
    if mode == 'same_loss' and t < 250:
        return []
    if mode in ('staggered', 'reassign'):
        # The reassignment moves only the first half of the surviving measurements,
        # preserving the exact measurement noise draws of same_loss.
        if t < 250:
            return [(1, 1, t+100 if mode == 'reassign' else t)]
        return [(0, 0, t)]
    return [(0, 0, t), (int(mode != 'relabeled'), 1, t)]


def evaluate(mode, data):
    p, r, v, ba, bg, am, wm, init, A, B = data
    true_tip, true_wall = hit(p, r)
    rho = .90 if mode in ('rho_naive', 'rho_joint') else float(mode == 'copies')
    assumed = rho if mode == 'rho_joint' else 0.
    f = Filter(p[0], v[0], r[0], init)
    all_ids = np.arange(N)
    steps = []
    schedule = []
    last = 0
    innovations = []
    for t in range(1, END):
        f.predict(am[t-1], wm[t-1])
        shots = events(mode, t)
        if shots:
            last = t
            residual = []
            for _, stream, j in shots:
                e = A[j] if stream == 0 else rho*A[j] + np.sqrt(1-rho**2)*B[j]
                measured = p[t] + e[:, :3]*SIGMA[:3]
                if mode == 'common_bias' and t >= START:
                    measured[:, 0] += .030
                rot = r[t] @ exp(e[:, 3:]*SIGMA[3:])
                residual.append(np.column_stack([measured-f.p, log(T(f.R) @ rot)]))
            k = len(shots)
            cov = np.full((k, k), assumed) + np.eye(k)*(1-assumed)
            R = np.kron(cov, np.diag(SIGMA**2))
            nis, _ = f.correct(all_ids, np.tile(HPOSE, (k, 1)), np.hstack(residual), R)
            if t >= START:
                innovations.append(nis/(6*k))
        if t < START:
            continue
        tip, wall = hit(f.p, f.R)
        err = lambda a: 1000*np.linalg.norm(a, axis=1)
        theta = np.rad2deg(np.linalg.norm(log(T(f.R)@r[t]), axis=1))
        steps.append(np.stack([err(tip-true_tip[t]), err(f.p-p[t]), theta, err(wall-true_wall[t])], axis=1))
        schedule.append([10*t, sum(i == 0 for i, _, _ in shots), sum(i == 1 for i, _, _ in shots), 10*(t-last)])
    e = np.hstack([p[t]-f.p, v[t]-f.v, log(T(f.R)@r[t]), ba[t]-f.ba, bg[t]-f.bg])
    nees = np.sum(e*np.linalg.solve(f.P, e[..., None])[..., 0], axis=1)
    x = np.stack(steps)
    assert x.shape == (200, N, 4) and np.isfinite(x).all()
    assert np.linalg.eigvalsh(f.P).min() > 0
    return x, np.array(schedule), nees, np.mean(innovations, axis=0) if innovations else [None]*N


def summary(key, x, schedule, nees, nis, age):
    """Every requested time counts. A withheld point never contributes a success."""
    good = schedule[:, 3] <= age
    out = x[good]
    result = dict(case=key, age_ms=age, packets=int(schedule[:, 1:3].sum()),
                  requested=len(x)*N, withheld_ms=int(sum(~good)*10), issued=len(out)*N,
                  tip20=int((out[:, :, 0] <= 20).sum()), centre20=int((out[:, :, 1] <= 20).sum()),
                  wall50=int((out[:, :, 3] <= 50).sum()), tip_over100=int((out[:, :, 0] > 100).sum()),
                  complete_pass=int(sum(x[:, :, 0].max(0) <= 20)) if good.all() else 0,
                  nees=round(float(nees.mean()), 6),
                  nis_per_dof=round(float(np.mean(nis)), 6) if nis[0] is not None else None)
    for q, name in enumerate(('tip_mm', 'centre_mm', 'angle_deg', 'wall_mm')):
        result['median_peak_'+name] = round(float(np.median(x[:, :, q].max(0))), 6)
        for label, stat in [('p95', lambda a: np.percentile(a, 95)), ('max', np.max)]:
            result[label+'_'+name] = round(float(stat(out[:, :, q])), 6) if len(out) else None
    return result


def save(name, rows):
    with (DOC/name).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def run():
    data = inputs()
    archive = {k: evaluate(k, data) for k in CASES}
    np.testing.assert_array_equal(archive['pair25'][0], archive['relabeled'][0])
    draws = lambda k: sorted((s, t) for j in range(START, END) for _, s, t in events(k, j))
    assert draws('one50') == draws('pair25')
    assert draws('same_loss') == draws('reassign')
    summaries, trials, series = [], [], {}
    for k, (x, schedule, nees, nis) in archive.items():
        rows = [summary(k, x, schedule, nees, nis, age) for age in (2500, 80, 30)]
        summaries.extend(rows)
        series[k] = dict(stats=rows, schedule=schedule.tolist(), median=np.median(x, axis=1).round(5).tolist())
        peak = x.max(axis=0)
        for i in range(N):
            a, b, c, d = [round(float(v), 6) for v in peak[i]]
            trials.append(dict(case=k, draw=i, peak_tip_mm=a, peak_centre_mm=b,
                               peak_angle_deg=c, peak_wall_mm=d, end_nees=round(float(nees[i]), 6),
                               mean_nis_per_dof=None if nis[i] is None else round(float(nis[i]), 6)))
        print(k, rows[0]['packets'], rows[0]['complete_pass'], rows[0]['median_peak_tip_mm'],
              rows[1]['withheld_ms'], rows[0]['nees'])
    save('budgets.csv', summaries)
    save('budget-trials.csv', trials)
    # Endpoint NEES is based on independent draws. Do not pool the correlated timeline as iid.
    low, high = chi2.ppf([.025, .975], 15*N)/N
    (DOC/'budgets.json').write_text(json.dumps(dict(n=N, interval=[low, high], series=series),
                                    separators=(',', ':'), allow_nan=False)+'\n')


if __name__ == '__main__':
    run()
