"""Re-score the compact radio tables without downloading original packets.

Files and attribution:
  links-csi.csv   J. Strohmayer & M. Kampel, doi:10.5281/zenodo.13950918
  schedule.csv    S. Dubal, S. Vispute, A. Deshmane & G. Ghumare, doi:10.17632/zycty7ksky.1
  bearings.csv, receivers.csv, quiet.csv   F. Euchner, D. Kellner, P. Stephan &
                  S. ten Brink, doi:10.18419/DARUS-4973
These datasets and adapted data are CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
The transformations and temporal controls are documented in bounds.md.
"""

import csv
import json
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).parent
A, DX, DY = np.split(np.loadtxt(ROOT / 'receivers.csv', delimiter=',', skiprows=1), 3, axis=1)
LO = A[:, :2].min(0) - 1.0
HI = A[:, :2].max(0) + 1.0


def norm(q):
    return np.linalg.norm(q, axis=-1)


def unit(q):
    return q / norm(q)[..., None]


FWD = unit(np.cross(DX, DY))


def steering(pos):
    direction = pos[..., None, :] - A
    pair = np.stack([(direction * FWD).sum(-1), (direction * DX).sum(-1)], axis=-1)
    return unit(pair)


@lru_cache(maxsize=8)
def grid(h, n=100):
    X, Y = np.meshgrid(*np.linspace(LO, HI, n).T)
    xy = np.column_stack([X.ravel(), Y.ravel()])
    return xy, steering(np.column_stack([xy, np.full(len(xy), h)])).reshape(-1, 8).T


def likelihood(q, z, w):
    p = np.array([*q, z]) - A
    b = np.stack([(p * FWD).sum(-1), (p * DX).sum(-1)], axis=-1)
    d = norm(b)[:, None]
    u = b / d
    scalar = (u * w).sum(-1, keepdims=True)
    grad = (w - scalar * u) / d
    return (-scalar.sum(), -(grad[:, :1] * FWD + grad[:, 1:] * DX).sum(0)[:2])


def observed(z, spacing=np.pi):
    a = np.arcsin(np.clip(np.angle(z) / spacing, -1, 1))
    return np.stack([np.cos(a), np.sin(a)], axis=-1) * (5 * np.abs(z) ** 6)[..., None]


def solve(w, h, exact=False, side=100):
    xy, g = grid(float(h), side)
    best = np.concatenate(
        [np.argmax(w[j : j + 192].reshape(-1, 8) @ g, axis=1) for j in range(0, len(w), 192)]
    )
    q = xy[best].copy()
    if exact:
        for i, row in enumerate(w):
            opt = minimize(
                likelihood, q[i], args=(h, row), method='BFGS', jac=True, options=dict(gtol=1e-8)
            )
            q[i] = opt.x
    return q


def table(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def links():
    groups = ['LB', 'LP', 'NB', 'NP']
    pairs = [(s, t) for s in groups for t in groups if s != t]
    index = {
        (row['train'], row['target'], row['method'], row['condition']): row
        for row in table('links-csi.csv')
    }
    assert len(index) == 48
    sets = []
    for method in ['tree', 'ratio']:
        results = []
        for source, target in pairs:
            measures = []
            for rule in ['source', 'local']:
                x = index[source, target, method, rule]
                counts = [
                    int(x[k]) for k in 'n_cal empty motion empty_ok motion_ok fp tp fp_starts'.split()
                ]
                measures.append([*counts, float(x['threshold'])])
            assert measures[0][1:5] == measures[1][1:5]
            assert measures[1][0] in (119, 120)
            results.append(measures)
        sets.append(results)
    a = np.asarray(sets[0])
    mean = np.stack([(a[:, :, 5] / a[:, :, 3]).mean(0), (a[:, :, 6] / a[:, :, 4]).mean(0)])
    assert sets[0][pairs.index(('NB', 'NP'))][0][5:7] == [94, 497]
    assert sets[0][pairs.index(('NB', 'NP'))][1][5:7] == [1, 474]
    print('Twelve directed changes. Mean FPR and recall', mean)
    return dict(pairs=pairs, sets=sets, means=mean.tolist())


def sessions():
    rows = np.loadtxt(ROOT / 'schedule.csv', delimiter=',', skiprows=1, dtype=int)
    outputs = []
    for train in [1, 2]:
        scored = rows[(rows[:, 0] == train) & (rows[:, 1] != 3)]
        blank = rows[(rows[:, 0] == train) & (rows[:, 1] == 3)]
        assert np.all(scored[:, 3] == scored[:, 4]) and len(blank) == 12
        result = np.full((491, 3), -1, dtype=int)
        result[scored[:, 2]] = scored[:, 3:]
        outputs.append(dict(bins=result.tolist(), negative=(blank[:, 4:] != 0).sum(0).tolist()))
    valid = rows[:, 1] != 3
    assert valid.sum() == 826 and (rows[valid, 3] == rows[valid, 5]).sum() == 426
    print('Elapsed-time control correct', valid.sum(), 'of', len(rows) - len(blank) * 2)
    return outputs


def prism():
    a = np.loadtxt(ROOT / 'bearings.csv', delimiter=',', skiprows=1)
    assert len(a) == 556 and a[0, 0] == 0 and a[-1, 1] == 33011
    assert np.array_equal(a[1:, 0], a[:-1, 1])
    w = observed(a[:, 11::2] * np.exp(1j * a[:, 10::2]))
    # As in the reference method, the height is supplied. Only the first setting uses label height.
    q = [solve(w, h, True) for h in [a[0, 9], -0.50, -0.75, -0.25]]
    err = np.asarray([[norm(p - a[:, i : i + 2]) for i in [5, 7]] for p in q])
    e = err[0, 0]
    stats = [e.mean(), np.mean(e * e) ** 0.5, np.median(e), np.quantile(e, 0.95)]
    np.testing.assert_allclose(stats, [0.322, 0.499, 0.227, 0.775], rtol=0, atol=0.0005)
    print('Planar human triangulation. MAE, RMS, median and P95 in m', np.round(stats, 5))
    opt = np.column_stack([a[:, [3, 4, 5, 6, 7, 8]], *q])
    # Plane-major, then target time. Retain distances above 20 mm in the denominator.
    scores = np.concatenate(
        [
            np.percentile(err, [50, 95, 100], axis=-1).transpose(1, 2, 0),
            (err <= 0.02).sum(-1)[..., None],
        ],
        axis=-1,
    )
    with (ROOT / 'prism.csv').open('w', newline='') as f:
        write = csv.writer(f, lineterminator='\n')
        write.writerow(['plane_m', 'target', 'groups', 'median_m', 'p95_m', 'max_m', 'within_20mm'])
        for i, height in enumerate([a[0, 9], -0.5, -0.75, -0.25]):
            for j, target in enumerate(['mean', 'last']):
                write.writerow(
                    [height, target, len(e), *np.round(scores[i, j, :3], 6), int(scores[i, j, 3])]
                )
    return dict(
        height=a[0, 9],
        receivers=A[:, :2].tolist(),
        rows=opt.round(5).tolist(),
        scores=scores.round(6).tolist(),
        worst=int(e.argmax()),
    )


def quiet():
    rows = table('quiet.csv')
    groups = ['empty', 'still', 'walk', 'robot']
    calibration = [r for r in rows if r['split'] == 'threshold' and r['eligible'] == 'True']
    assert len(calibration) == 358
    targets = [[r for r in rows if r['split'] == 'test' and r['key'] == g] for g in groups]
    assert list(map(len, targets)) == [2605, 82, 560, 1290]
    positions = np.array([[float(q['ungated_x']), float(q['ungated_y'])] for q in targets[0]])
    assert np.isfinite(positions).all() and len(positions) == 2605
    out = []
    with (ROOT / 'trigger.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(
            [
                'metric',
                'condition',
                'consecutive',
                'threshold',
                'seconds',
                'eligible',
                'marked',
                'starts',
            ]
        )
        for field in ['decorrelation', 'residual', 'rssi_sd']:
            cut = float(np.quantile([float(q[field]) for q in calibration], 0.99, method='higher'))
            result = []
            for width in [1, 2, 3]:
                values = []
                for k, g in enumerate(targets):
                    valid = np.array([r['eligible'] == 'True' for r in g])
                    alarms = np.array([bool(r[field]) and float(r[field]) > cut for r in g]) & valid

                    def runs(mask):
                        return (
                            np.convolve(mask.astype(int), np.ones(width, dtype=int))[: len(mask)]
                            == width
                        )

                    hit = runs(alarms)
                    v = [
                        len(g),
                        int(runs(valid).sum()),
                        int(hit.sum()),
                        int((hit & ~np.r_[False, hit[:-1]]).sum()),
                    ]
                    values.append(v)
                    writer.writerow([field, groups[k], width, cut, *v])
                result.append(values)
            out.append(dict(cut=cut, counts=result))
    assert [x[2] for x in out[0]['counts'][0]] == [26, 1, 474, 31]
    assert out[1]['counts'][0][0][2] == 1215
    print('Empty one-second positions', len(positions), 'two-slot trigger', out[0]['counts'][1])
    return dict(scores=out, falseXY=positions.round(3).tolist())


if __name__ == '__main__':
    doc = dict(links=links(), sessions=sessions(), prism=prism(), quiet=quiet())
    (ROOT / 'radio_checks.json').write_text(
        json.dumps(doc, allow_nan=False, separators=(',', ':')) + '\n'
    )
