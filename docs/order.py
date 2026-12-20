"""A path, a clock and a phase return. All position columns are in millimetres.

Y. Cao and A. Dhekne, UTrack3D, example 2, doi:10.5281/zenodo.11496545 (2024).
Input and adapted numerical traces: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Use the archived spatial fit. Reconstruct relative time from the three packet logs.
Changes include a fixed crop, interpolation, reversed order and artificial phase gaps.
Read the optional ZIP without extracting or running any code from it.
"""

import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

ROOT = Path(__file__).parent
SOURCE = 'f4733fe402ebfeb97bd27ac7a4cab622f3feb9430dc11e1b26141bf1f27eaf7a'
WAVELENGTH = 299792458e3 / 3.993e9
TAU = 2 * np.pi
RAD = WAVELENGTH / TAU
GAPS = (1, 2, 3, 4, 6, 8, 12)


def norm(x):
    return np.linalg.norm(x, axis=-1)


def wrap(x):
    return (x + np.pi) % TAU - np.pi


def phase_track(z):
    """Model the released update. Keep actual observations distinct from predictions."""
    c = np.zeros_like(z)
    last = np.zeros(z.shape[1], int)
    board = np.arange(len(last))
    returns = []
    for i in range(1, len(z)):
        good = np.isfinite(z[i])
        forecast = c[i - 1] if i == 1 else 2 * c[i - 1] - c[i - 2]
        delta = wrap(z[i] - z[last, board])
        c[i] = np.where(good, c[i - 1] + delta, forecast)
        for b in board[good & (i - last > 1)]:
            residual = wrap(c[i, b] - c[last[b], b] - delta[b]) * RAD
            returns.append((i + 1, b + 1, i - last[b] - 1, residual))
        last[good] = i
    return c, returns


def read_zip(path):
    with open(path, 'rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == SOURCE
    with zipfile.ZipFile(path) as archive:

        def read(name):
            return archive.read('UTrack3D-main/' + name)

        saved = loadmat(io.BytesIO(read('matlab_analysis_scripts/results/tmp.mat')), squeeze_me=True)
        log = loadmat(io.BytesIO(read('output/tracking_results.mat')), squeeze_me=True)
        folder = 'raw_data/test2/'
        config = json.loads(read(folder + 'expr_description.json'))
        epochs = np.full((len(log['est_positions']) + 1, 3), np.nan)
        for b, name in enumerate(config['cir_files']):
            rows = [line.split(',') for line in read(folder + name).decode().splitlines()]
            sequence, ticks = np.array([[v[3], v[5]] for v in rows if len(v) == 209], int).T
            assert sequence[0] == 1 and np.all(np.diff(sequence) > 0)
            seconds = ticks * 1e-6 + np.r_[0, np.cumsum(np.diff(ticks) < 0)] * (
                2**40 / (499.2e6 * 128)
            )
            assert (np.diff(seconds) > 0).all()
            epochs[sequence - 1, b] = seconds - seconds[0]
    # The released tracker stops before the final packet.
    clock = np.nanmedian(epochs, axis=1)[:-1]
    assert (np.diff(clock) > 0).all()
    start, tail, first, cut = log['align_indices']
    t = clock[start:-tail] - clock[start]
    ts = log['gt_time'] - log['gt_time'][first]
    marker = log['gt_marker_positions'][:, [8, 6, 7]] * [1.0, -1.0, 1.0]
    marker -= marker[first:-cut].mean(axis=0)
    np.testing.assert_allclose(marker[first:-cut], saved['aligned_true'], atol=1e-10)
    radio = saved['aligned_est'] * 1000
    marker *= 1000
    dist, nearest = cKDTree(marker[first:-cut]).query(radio)
    nearest += first
    np.testing.assert_allclose(dist, 1000 * saved['errors'], atol=1e-7)
    assert ts[0] <= t[0] and t[-1] + 0.1 <= ts[-1] and (np.diff(ts) > 0).all()

    def sample(dt):
        return np.stack([np.interp(t + dt, ts, y) for y in marker.T], axis=1)

    np.savetxt(
        ROOT / 'order.csv',
        np.c_[t, radio, ts[nearest], marker[nearest], sample(0.0), sample(0.1)],
        fmt='%.10f',
        delimiter=',',
        comments='',
        header='t_s,x_mm,y_mm,z_mm,near_s,near_x,near_y,near_z,same_x,same_y,same_z,later_x,later_y,later_z',
    )
    ok = np.vectorize(lambda a: bool(np.all(a)))(log['peak_indices'])
    z = np.where(ok, log['peak_phasediffs'].astype(float), np.nan)
    np.testing.assert_allclose(phase_track(z)[0], log['accum_phasediff'], atol=1e-9)
    with (ROOT / 'phase.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['t_s', 'first_rad', 'second_rad', 'third_rad'])
        w.writerows([format(v, '.15g') if np.isfinite(v) else '' for v in r] for r in np.c_[clock, z])


def path():
    table = np.loadtxt(ROOT / 'order.csv', delimiter=',', skiprows=1)
    t, p, near, q, ref, late = (
        table[:, i] for i in (0, slice(1, 4), 4, slice(5, 8), slice(8, 11), slice(11, 14))
    )
    assert len(t) == 1664 and (np.diff(t) > 0).all()
    # Even restricting the reference to the 962 selected points recovers every minimum.
    assert len(np.unique(near)) == 962 and (np.diff(near) < 0).sum() == 42
    np.testing.assert_allclose(cKDTree(q).query(p)[0], norm(p - q), atol=1e-7)
    scores = []
    for reverse in [False, True]:
        x = p[::-1] if reverse else p
        for j, target in enumerate([(q[::-1] if reverse else q), ref, late]):
            err = norm(x - target)
            scores.append(
                [*np.percentile(err, [50, 90, 95, 100]).round(5).tolist(), int((err > 20).sum())]
            )
    assert scores[0] == scores[3]
    np.testing.assert_allclose(
        np.array(scores)[:5, 1], [14.626, 16.349, 27.116, 14.626, 340.153], atol=0.00051
    )
    # Short format for the interactive figure. Input CSV retains higher precision.
    rows = table.round(3)
    rows[:, [0, 4]] = table[:, [0, 4]].round(7)
    print('Order and timing. n =', len(t), 'P90 mm', [s[1] for s in scores])
    return dict(rows=rows.tolist(), scores=scores)


def phase():
    raw = np.genfromtxt(ROOT / 'phase.csv', delimiter=',', skip_header=1)
    t, z = raw[:, 0], raw[:, 1:]
    assert z.shape == (2070, 3) and np.isfinite(z[0]).all() and np.all(np.diff(t) > 0)
    c, events = phase_track(z)
    changed = sum(int(abs(e[-1]) > 0.1) for e in events)
    assert (len(events), changed) == (42, 41)
    rows = []
    with (ROOT / 'winding.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(
            [
                'hidden',
                'speed_m_s',
                'guard_mm',
                'windows',
                'impossible',
                'ambiguous',
                'unique',
                'wrong_unique',
                'wrong_short',
                'wrong_previous',
                'wrong_prediction',
                'median_gap_ms',
            ]
        )
        for L in GAPS:
            i = np.arange(4, len(t) - L - 1)
            good = np.isfinite(z).all(1)
            i = i[np.logical_and.reduce([good[i + j] for j in range(-4, L + 2)])]
            j = i + 1 + L
            delta = (t[j] - t[i])[:, None]
            recent = (c[i] - c[i - 1]) * RAD
            observed = wrap(z[j] - z[i]) * RAD
            target = (c[j] - c[i]) * RAD
            np.testing.assert_allclose(wrap((target - observed) / RAD), 0, atol=1e-10)
            nearest = observed + WAVELENGTH * np.rint(((L + 1) * recent - observed) / WAVELENGTH)

            def wrong(q):
                return np.max(abs(q - target), axis=1) > WAVELENGTH / 2

            for speed in [0.10, 0.35, 0.65, 1.45]:
                for guard in [0, 4, 8]:
                    bound = 2000 * speed * delta + guard
                    low = np.ceil((-bound - observed) / WAVELENGTH)
                    high = np.floor((bound - observed) / WAVELENGTH)
                    unique = (high == low).all(1)
                    impossible = (high < low).any(1)
                    ambiguous = ~(unique | impossible)
                    bad = unique & wrong(observed + WAVELENGTH * low)
                    assert not np.any(bad & (abs(target) <= bound + 1e-8).all(1))
                    counts = [
                        len(i),
                        impossible.sum(),
                        ambiguous.sum(),
                        unique.sum(),
                        bad.sum(),
                        wrong(observed).sum(),
                        wrong(observed + L * recent).sum(),
                        wrong(nearest).sum(),
                    ]
                    row = [
                        L,
                        speed,
                        guard,
                        *map(int, counts),
                        round(float(np.median(delta)) * 1000, 4),
                    ]
                    w.writerow(row)
                    rows.append(row)
    # A tight, violated bound can leave one plausible cycle count on every board.
    slow = next(r for r in rows if r[:3] == [12, 0.1, 4])
    assert slow[3:8] == [1783, 0, 0, 1783, 266]
    print('Deliberately low speed', slow)
    print('Phase returns', len(events), 'above 0.1 mm', changed)
    print('0.65 m/s, guard 4 mm', [q for q in rows if q[1:3] == [0.65, 4]])
    return dict(wavelength=WAVELENGTH, returns=len(events), changed=changed, gaps=rows)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        if len(sys.argv) != 3 or sys.argv[1] != '--from-archive':
            raise SystemExit('Optional argument: --from-archive UTrack3D-main.zip')
        read_zip(sys.argv[2])
    result = dict(doi='10.5281/zenodo.11496545', path=path(), phase=phase())
    (ROOT / 'order.json').write_text(
        json.dumps(result, separators=(',', ':'), allow_nan=False) + '\n'
    )
