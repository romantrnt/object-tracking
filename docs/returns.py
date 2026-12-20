"""Two stationary occlusion datasets. The 30 rows of returns.csv are derived measurements.
K. Rijnieks (2026), Lighthouse Stylus: Tracking Characterization Dataset v2.1.0.
https://doi.org/10.5281/zenodo.23338806
D. Niehorster, L. Li and M. Lappe (2017), ViveTestCodeData v1.0.0, Figure 8.
https://doi.org/10.5281/zenodo.569884
Both inputs and the derived numeric tables are CC BY 4.0.
https://creativecommons.org/licenses/by/4.0/
Changes: average each 180-frame headset hold. Keep each single stylus reading.
Convert metres to millimetres and centre each instrument separately.
"""
import csv
import hashlib
import io
from itertools import combinations
import json
from pathlib import Path
import sys
import tarfile
import zipfile

import numpy as np
from scipy.spatial.distance import cdist

DOC = Path(__file__).parent
STYLUS = 'd4ec06b912eb113b22d5c589651d53227b22ce8ffca5b0f6bc79c9e86dca7d60'
HEADSET = 'feb3abf49a64ece8b4308dfd7ad937c67591fbf6223b24267f96c12fd9235b27'


def import_sources(archive, vive):
    """Optional. Read one identified member per archive into memory without extracting a tree."""
    import h5py
    with tarfile.open(archive, 'r:gz') as tar:
        entry, = [e for e in tar if e.isfile() and e.name.endswith('/data/occlusion_recovery_2026-07-20.csv')]
        buf = tar.extractfile(entry).read()
    assert hashlib.sha256(buf).hexdigest() == STYLUS
    rows = list(csv.DictReader(io.StringIO(buf.decode())))
    assert [int(r['trial']) for r in rows] == list(range(1, 11))
    first = np.array([[float(row[c+'_m']) for c in 'XYZ'] for row in rows])
    with zipfile.ZipFile(vive) as z:
        path, = [k for k in z.namelist() if k.endswith('/data/figure 8/cover_uncover_HMD3.mat')]
        raw = z.read(path)
    assert hashlib.sha256(raw).hexdigest() == HEADSET
    with h5py.File(io.BytesIO(raw), 'r') as f:
        a = np.asarray(f['data'], float).T
    assert a.shape == (20, 180, 6)
    second = a[:, :, :3].mean(1)
    with (DOC/'returns.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['record', 'trial', 'x_mm', 'y_mm', 'z_mm'])
        for key, x in [('stylus', first), ('headset', second)]:
            for i, p in enumerate(1000*(x-x.mean(0))):
                w.writerow([key, i+1, *[f'{v:.10f}' for v in p]])


def radii(x):
    """Enumerate centres supported by at most four points, in their affine hulls."""
    candidates = [x]
    for n in (2, 3, 4):
        idx = np.array(list(combinations(range(len(x)), n)))
        w = x[idx]
        a = w[:, 1:] - w[:, :1]
        keep = np.linalg.matrix_rank(a) == n-1
        b = a[keep]
        offset = np.linalg.pinv(b) @ ((b*b).sum(2, keepdims=True)/2)
        candidates.append(w[keep, 0] + offset[:, :, 0])
    centres = np.concatenate(candidates)
    distances = cdist(centres, x)
    order = np.sort(distances, axis=1)
    rows = []
    for n, i in enumerate(order.argmin(0), 1):
        r = order[i, n-1]
        included = np.flatnonzero(distances[i] <= r+1e-6)+1
        assert len(included) >= n
        rows.append(dict(radius=round(float(r), 8), centre=centres[i].round(8).tolist(),
                         trials=included.tolist()))
    return rows


def run():
    with (DOC/'returns.csv').open() as f:
        rows = list(csv.DictReader(f))
    records = []
    for key, n, cap in [('stylus', 10, 3), ('headset', 20, 16)]:
        series = [v for v in rows if v['record'] == key]
        assert [int(v['trial']) for v in series] == list(range(1, n+1))
        x = np.array([[float(v[c+'_mm']) for c in 'xyz'] for v in series])
        assert abs(x.mean(0)).max() < 1e-8
        D = cdist(x, x)
        i, j = np.unravel_index(D.argmax(), D.shape)
        balls = radii(x)
        radius = balls[-1]['radius']
        # Independent certificate for these particular data: the endpoints of the diameter.
        d = D[i, j]
        midpoint = (x[i]+x[j])/2
        radial = np.linalg.norm(x-midpoint, axis=1)
        assert abs(radius-d/2) < 1e-6 and abs(radial.max()-radius) < 1e-6
        assert sum(b['radius'] <= 20 for b in balls) == cap
        print(key, int(i+1), int(j+1), round(d, 6), radius, cap)
        records.append(dict(id=key, xyz=x.tolist(), bounds=balls, pair=[int(i+1), int(j+1)]))
    (DOC/'returns.json').write_text(json.dumps(records, separators=(',', ':'), allow_nan=False)+'\n')


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--from-archives':
        import_sources(*sys.argv[2:])
    elif len(sys.argv) != 1:
        raise SystemExit('Use returns.py [--from-archives STYLUS.tar.gz VIVE.zip]')
    run()
