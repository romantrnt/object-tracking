"""Static point localization bounds in the same room as src/room.rs."""
import json
from itertools import combinations
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
N = 40
LEVELS = np.arange(.125, 3., .25)
CUTS = [.65, 1.5, 2.5]
ANGLE_MRAD = 1.
RANGE_MM = 80.
XY = [(.6, .6), (9.4, .6), (9.4, 9.4), (.6, 9.4)]
CORNERS = [(x, y, z) for z in (2.75, .65) for x, y in XY]
CENTER = (5., 5., 2.9)
LOW = np.array([2., 3.365, 0.])
HIGH = np.array([8., 3.435, 2.4])


def grid(levels):
    axis = (np.arange(N) + .5) * 10 / N
    z, y, x = np.meshgrid(levels, axis[::-1], axis, indexing='ij')
    return np.column_stack([a.ravel() for a in (x, y, z)])


def exterior(points):
    return ((points < LOW) | (points > HIGH)).any(axis=1)


def clear(points, node):
    """Segment versus closed screen box. Nodes are always outside the box."""
    low, high = np.zeros(len(points)), np.ones(len(points))
    for k in range(3):
        d = points[:, k] - node[k]
        parallel = abs(d) < 1e-9
        if not LOW[k] <= node[k] <= HIGH[k]:
            high[parallel] = -1.
        t = np.where(parallel, 1., d)
        a, b = (LOW[k] - node[k]) / t, (HIGH[k] - node[k]) / t
        low = np.where(parallel, low, np.maximum(low, np.minimum(a, b)))
        high = np.where(parallel, high, np.minimum(high, np.maximum(a, b)))
    return (low > high) | (low >= 1.)


def contributions(points, node):
    delta = points - node
    d2 = (delta ** 2).sum(axis=1)[:, None, None]
    assert np.all(d2 > 0)  # no grid centre coincides with a sensor
    radial = delta[:, :, None] * delta[:, None, :] / d2
    # Inverse square millimetres. At one metre, 1 mrad subtends 1 mm.
    bearing = (np.eye(3) - radial) / (ANGLE_MRAD ** 2 * d2)
    visible = clear(points, node).astype(int)
    return bearing, bearing * visible[:, None, None], radial, visible


def combined(points, nodes):
    parts = [contributions(points, node) for node in nodes]
    return tuple(sum(values) for values in zip(*parts))


def bound(info):
    """sqrt(trace(inv(J))). Singular cases are infinite, never pseudoinverted."""
    ev = np.linalg.eigvalsh(info)
    good = ev[:, 0] > 1e-10 * ev[:, 2]
    result = np.full(len(info), np.inf)
    result[good] = np.sqrt((1 / ev[good]).sum(axis=1))
    return result


def stats(values):
    finite = values[np.isfinite(values)]
    return dict(count=len(finite), invalid=len(values) - len(finite),
                p50=round(float(np.median(finite)), 4),
                p95=round(float(np.quantile(finite, .95)), 4),
                max=round(float(finite.max()), 4))


def slice_values(values, scale):
    rounded = np.rint(np.where(np.isfinite(values), values * scale, -2))
    rounded[np.isnan(values)] = -1
    return rounded.astype(int).reshape(len(CUTS), -1).tolist()


def best_four(points, nodes):
    """Oracle subset. All layouts are scored at the same points with N1–4 clear."""
    best = np.full(len(points), np.inf)
    parts = [contributions(points, n) for n in nodes]
    for subset in combinations(parts, 4):
        present = sum(item[3] for item in subset) == 4
        if present.any():
            trial = bound(sum(item[1][present] for item in subset))
            best[present] = np.minimum(best[present], trial)
    assert np.isfinite(best).all()
    return best


def study():
    volume, slices = grid(LEVELS), grid(CUTS)
    points = np.vstack((volume, slices))
    keep = exterior(points)
    assert keep[:len(volume)].sum() == 18960
    # Independent parity check against the WebAssembly visibility experiment.
    visibility = np.array([clear(slices, node) for node in CORNERS[:4]])
    reference = json.loads((HERE / 'layouts.json').read_text())
    for i, cut in enumerate(reference['slices']):
        region = slice(i * N * N, (i + 1) * N * N)
        mask = exterior(slices[region])
        for k, ids in enumerate(([0, 2], [0, 1, 2, 3])):
            views = visibility[ids, region].sum(axis=0)[mask]
            assert np.bincount(views, minlength=len(ids)+1).tolist() == cut['counts'][k]
    # One bearing and ranges to coplanar anchors at their own height lack rank.
    assert np.isinf(bound(contributions(slices[:20], CORNERS[0])[0])).all()
    plane = np.array([[5., 5., 2.75]])
    assert np.isinf(bound(combined(plane, CORNERS[:4])[2]))[0]
    assert np.isfinite(bound(combined(plane, CORNERS)[2]))[0]

    candidates = [(x, y, 2.9) for x in (1, 3, 5, 7, 9) for y in (1, 3, 5, 7, 9)]
    valid = volume[exterior(volume)]
    base = combined(valid, CORNERS)[1]
    scores = []
    for node in candidates:
        result = stats(bound(base + contributions(valid, node)[1]))
        scores.append((result['invalid'], result['p95'], node))
    best = min(scores)[2]  # 4 decimal places, ties broken lexicographically
    layouts = {'4': CORNERS[:4], '5': CORNERS[:4]+[CENTER], '8': CORNERS,
               '9': CORNERS+[CENTER], 'shift': CORNERS+[best]}
    # Mirrored obstacle placement, original sensors. Never used for selection.
    # By symmetry this is equivalent to reflecting the nodes across Y = 5.
    common = valid[combined(valid, CORNERS[:4])[3] == 4]
    entries = []
    results = {}
    for name, nodes in layouts.items():
        opening, blocked, radio, n = combined(points, nodes)
        values = dict(open=bound(opening), screen=bound(blocked), range=bound(radio))
        values['equal'] = values['screen'] * np.sqrt(np.maximum(n, 1)/4)
        results[name] = values
        summary, maps = {}, {}
        for metric, series in values.items():
            mask = keep if metric in ('screen', 'equal') else np.ones(len(points), bool)
            summary[metric] = stats(series[:len(volume)][mask[:len(volume)]])
            if metric != 'equal':
                layers = np.where(mask, series, np.nan)[len(volume):]
                maps[metric] = slice_values(layers, 100 if metric == 'range' else 10)
        flipped_nodes = [(x, 10. - y, z) for x, y, z in nodes]
        summary['mirror'] = stats(bound(combined(valid, flipped_nodes)[1]))
        summary['best4'] = stats(best_four(common, nodes))
        entries.append(dict(id=name, nodes=nodes, summary=summary, maps=maps))
    for key in ('open', 'screen', 'range'):
        for small, big in [('4', '5'), ('4', '8'), ('5', '9'), ('8', '9'), ('8', 'shift')]:
            assert np.all(results[big][key] <= results[small][key] + 1e-7)
    for entry in entries[:4]:
        assert entry['summary']['screen'] == entry['summary']['mirror']
    assert entries[3]['summary']['best4']['p95'] <= entries[1]['summary']['best4']['p95']
    return dict(n=N, z=CUTS, levels=LEVELS.tolist(), angle_mrad=ANGLE_MRAD,
                sigma_range_mm=RANGE_MM, layouts=entries,
                search=[[*node[:2], p95] for _, p95, node in scores])


if __name__ == '__main__':
    data = study()
    encoded = json.dumps(data, allow_nan=False, separators=(',', ':')) + '\n'
    assert len(encoded) < 300000
    (HERE / 'survey.json').write_text(encoded)
    for row in data['layouts']:
        print(row['id'], row['nodes'][-1], row['summary'])
