"""Optional raw reconstruction from ESPARGOS-0007 V1.
F. Euchner, D. Kellner, P. Stephan & S. ten Brink (2025), doi:10.18419/DARUS-4973.
The adapted tables use CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Read the public experiment offline. Export relative times and aggregate measurements.
Recompute single-source bearings and a separate empty-room power scan.
See bounds.md#prism for the specific records, schemas and setup.
"""

from functools import lru_cache
from pathlib import Path
import sys
import struct
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.sparse.linalg import LinearOperator, eigsh
from tensorflow.core.example.example_pb2 import Example
from tensorflow.core.framework.tensor_pb2 import TensorProto
from google_crc32c import value

OUT = Path(__file__).parent
SEED = 12701
PANE = -0.5
FILES = {
    'empty': ('empty-room', '162991b034de9d038f7f7f5d974b2863f9f1aab7421a42afb205c7f6b7137b3d'),
    'still': (
        'human-helmet-standing-center-1',
        'b7143ddf7c32a0865ea1d8f84a1ba15171baa457c66133835261130bfa82acfc',
    ),
    'walk': (
        'human-helmet-randomwalk-1',
        '301c1e251fb0ce5525a9bdad5174b4cb558220b023d0bdc3a0db08dbb71e36b4',
    ),
    'robot': ('circle-1', '6bd74b020b426464b030279439127f8fd70a5f50acd530292c409badc6f6c50d'),
}


def verified(file, digest):
    with file.open('rb') as handle:
        if hashlib.file_digest(handle, 'sha256').hexdigest() != digest:
            raise ValueError(f'Unexpected file {file.name}')
    return file


def path_for(key):
    return folder / ('espargos-0007-' + FILES[key][0] + '.tfrecords')


def norm(a):
    return np.linalg.norm(a, axis=-1)


def unit(a):
    return a / norm(a)[..., None]


def tr(z):
    return z.swapaxes(-1, -2)


def initialize(directory):
    global folder, TX, A, DX, DY, FWD, M, SPACE, LO, HI
    folder = Path(directory)
    spec = verified(
        folder / 'spec.json', 'afbf1fd15045188d9c71f8c7f01332f216171d36713d51ee135e5f47e4cc14e0'
    )
    SPEC = json.loads(spec.read_text())
    TX = {bytes.fromhex(s['mac'].replace(':', '')): i for i, s in enumerate(SPEC['transmitters'])}
    A = np.array([v['location'] for v in SPEC['antennas']])
    DX = np.array([v['rightvector'] for v in SPEC['antennas']])
    DY = np.array([v['upvector'] for v in SPEC['antennas']])
    FWD = unit(np.cross(DX, DY))
    assert np.max(np.abs(FWD - np.array([v['normalvector'] for v in SPEC['antennas']]))) < 0.0002
    M = 4 * 8 * 53
    SPACE = 2 * np.pi * 0.06 * SPEC['frequency'] / 299792458
    LO = A[:, :2].min(0) - 1
    HI = A[:, :2].max(0) + 1
    for key, (_, digest) in FILES.items():
        verified(path_for(key), digest)
    np.savetxt(
        OUT / 'receivers.csv',
        np.c_[A, DX, DY],
        delimiter=',',
        fmt='%.8f',
        comments='',
        header='x_m,y_m,z_m,right_x,right_y,right_z,up_x,up_y,up_z',
    )


def crc(data):
    r = value(data)
    return (((r >> 15) | (r << 17)) + 0xA282EAD8) & 0xFFFFFFFF


def frames(path):
    with path.open('rb') as stream:
        while b := stream.read(12):
            n, c = struct.unpack('<QI', b)
            if n > 65536 or c != crc(b[:8]):
                raise ValueError('Length or header CRC')
            raw = stream.read(n)
            if len(raw) != n or crc(raw) != struct.unpack('<I', stream.read(4))[0]:
                raise ValueError('Truncated or corrupt payload')
            yield raw


def packets(key):
    for raw in frames(path_for(key)):
        d = Example.FromString(raw).features.feature

        def obj(k):
            if k not in d:
                raise KeyError(k)
            return TensorProto.FromString(d[k].bytes_list.value[0])

        def unpack(k, ty, dtype, shape):
            tt = obj(k)
            if tt.dtype != ty or tuple(q.size for q in tt.tensor_shape.dim) != shape:
                raise ValueError(k)
            return np.frombuffer(tt.tensor_content, dtype=dtype).reshape(shape)

        mac = obj('mac')
        assert mac.dtype == 7 and len(mac.string_val) == 1
        tx = TX.get(mac.string_val[0], -1)
        assert ('pos' in d) == (key != 'empty')
        p = np.full(3, np.nan) if key == 'empty' else unpack('pos', 2, '<f8', (3,))
        yield (
            float(unpack('time', 2, '<f8', ())),
            tx,
            p,
            unpack('rssi', 1, '<f4', (4, 2, 4)),
            unpack('csi', 8, '<c8', (4, 2, 4, 53)),
        )


def blocks(key, n=512):
    buf = []
    for row in packets(key):
        buf.append(row)
        if len(buf) == n:
            yield tuple(map(np.asarray, zip(*buf)))
            buf = []
    if buf:
        yield tuple(map(np.asarray, zip(*buf)))


def usable_blocks(key):
    # Match the packet ledger. Preserve the original time base across rejected packets.
    last = -np.inf
    for t, tx, p, r, h in blocks(key):
        if last == -np.inf:
            origin = t.min()
        if np.any(np.diff(t) <= 0):
            j = np.argsort(t, kind="stable")
            # One packet reordered by 39 ms inside the same one-second robot slot.
            assert key == "robot" and np.all(np.floor(t - origin) == np.floor(t[j] - origin))
            t, tx, p, r, h = t[j], tx[j], p[j], r[j], h[j]
        assert t[0] > last and (np.diff(t) > 0).all()
        last = t[-1]
        ok = (
            (tx >= 0)
            & np.isfinite(r).all((1, 2, 3))
            & np.isfinite(h).all((1, 2, 3, 4))
            & (np.abs(h).max(-1) > 0).all((1, 2, 3))
        )
        if not ok.any():
            continue
        if ok.all():
            yield t, tx, p, r, h
        else:
            yield t[ok], tx[ok], p[ok], r[ok], h[ok]


def weighted(r, h):
    # RSSI is a power level in dB. Apply the amplitude ratio.
    # A uniform permutation over 53 tones cancels in the Gram and spatial covariances.
    return (h * np.power(10.0, 0.05 * r)[..., None]).reshape(len(h), M)


@lru_cache(maxsize=4)
def table_for(key):
    samples = []
    for t, tx, p, r, h in usable_blocks(key):
        samples.append(
            pd.DataFrame(dict(t=t, tx=tx, x=p[:, 0], y=p[:, 1], z=p[:, 2], rssi_db=r.mean((1, 2, 3))))
        )
    data = pd.concat(samples, ignore_index=True)
    data.t = data.t - data.t.iloc[0]
    assert len(data) == dict(empty=194286, still=5041, walk=33011, robot=77076)[key]
    return data


def data(key):
    f = table_for(key)
    x = np.empty((len(f), M), np.complex64)
    a = 0
    for t, tx, p, r, h in usable_blocks(key):
        x[a : a + len(t)] = weighted(r, h)
        assert np.array_equal(tx, f.tx.values[a : a + len(t)])
        a += len(t)
    assert a == len(f)
    return f, x


def modes(x, k=2):
    """Right singular subspace, Hermitian matvec avoids a 1696-square sample scatter.
    Returned columns form a basis V. A new complex row x is detrended by x - x V V*.
    """
    y = np.ascontiguousarray(x, np.complex64)
    m = y.shape[1]

    def apply(v):
        return (y.T @ (y @ v).conj()).conj()

    rng = np.random.default_rng(SEED)
    v = rng.standard_normal(m) + 1j * rng.standard_normal(m)
    w, u = eigsh(
        LinearOperator((m, m), matvec=apply, dtype=y.dtype),
        v0=v.astype(y.dtype),
        k=k,
        which='LA',
        tol=1e-6,
    )
    order = np.argsort(-w)
    w, u = w[order], u[:, order]
    v = np.linalg.qr(u)[0]
    residual = norm((apply(v) - v * w).T) / w
    assert np.max(residual) < 0.0003, residual
    return v, w / np.vdot(y, y).real, residual


def basis(f, x, k=2):
    vc = []
    ratios = []
    res = []
    for id in range(4):
        v, p, err = modes(x[f.tx.values == id], k)
        vc.append(v)
        ratios.append(p)
        res.append(err)
    return np.array(vc), np.array(ratios), np.array(res)


def detrend(x, v):
    return x - (x @ v) @ v.conj().T


def covariances(x, tx, V=None):
    """One azimuth covariance per packet and array, summing both rows and all tones."""
    out = np.empty((len(tx), 4, 4, 4), np.complex64)
    for source in range(4):
        idx = tx == source
        h = x[idx]
        if V is not None:
            h = detrend(h, V[source])
        z = h.reshape(-1, 4, 2, 4, 53).transpose(0, 1, 3, 2, 4).reshape(-1, 4, 4, 106)
        out[idx] = z @ tr(z.conj())
    return out


def per_packet(x, tx, V):
    return np.concatenate(
        [covariances(x[a : a + 512], tx[a : a + 512], V) for a in range(0, len(tx), 512)]
    )


def peaks(R):
    """One incoming plane wave. Forward/backward covariance equals unitary MUSIC here.
    Construct the polynomial through the lags of the orthogonal projector.
    """
    n = R.shape[-1]
    f = (R.astype(np.complex128) + R[..., ::-1, ::-1].conj()) / 2
    _, B = np.linalg.eigh(f)
    s = B[..., -1]
    proj = np.eye(n) - s[..., None] * s.conj()[..., None, :]
    coeff = np.stack(
        [np.trace(proj, axis1=-2, axis2=-1, offset=i) for i in range(n - 1, -n, -1)], axis=-1
    )
    roots = []
    for line in coeff.reshape(-1, 2 * n - 1):
        z = np.roots(line)
        z = z[np.abs(z) < 1]
        roots.append(z[np.argmax(np.abs(z))])
    return np.asarray(roots).reshape(R.shape[:-2])


def paper_bins(f):
    t = f.t.to_numpy()
    a = 0
    while a < len(t):
        b = np.searchsorted(t, t[a] + 1.0, side='right')
        if np.unique(f.tx.values[a:b]).size == 4:
            yield a, b
        a = b


def reduce_groups(f, S, pairs):
    T = f.tx.to_numpy()
    out = []
    for a, b in pairs:
        x = T[a:b]
        out.append(sum(S[a:b][x == k].mean(0, dtype=np.complex128) for k in range(4)))
    return np.stack(out)


def steering_vector(points):
    # Direction cosine across adjacent columns, for the measured pitch, frequency and 3D baselines.
    d = unit(points[..., None, :] - A)
    phase = SPACE * np.sum(d * DX, axis=-1)
    return np.exp(1j * phase[..., None] * np.arange(1, 4)).reshape(*points.shape[:-1], 12)


def front(r):
    # A normalized Bartlett score per array, 1/4 constant removed. No dynamic reweighting.
    trr = np.trace(r, axis1=-2, axis2=-1).real
    assert (trr > 0).all()
    return (
        0.5
        * np.stack([np.trace(r, axis1=-2, axis2=-1, offset=d) for d in (1, 2, 3)], axis=-1)
        / trr[..., None]
    )


def plane(xy, height=PANE):
    return np.concatenate([xy, np.full(xy.shape[:-1] + (1,), height)], axis=-1)


@lru_cache(maxsize=2)
def spectrum_grid(height=PANE):
    x, y = np.meshgrid(*[np.arange(a, b + 0.001, 0.12) for a, b in zip(LO, HI)])
    xy = np.column_stack([x.ravel(), y.ravel()])
    return xy, steering_vector(plane(xy, height))


def beam(B, mask=None, height=PANE):
    h = B.copy()
    if mask is not None:
        h[:, ~mask] = 0
    h = h.reshape(len(B), -1)
    x, F = spectrum_grid(height)
    # Re(A B) for many candidate locations, avoid storing a complex score cube.
    G = np.c_[F.real, -F.imag].T.copy()
    m = np.c_[h.real, h.imag]
    best = np.concatenate([np.argmax(m[a : a + 192] @ G, axis=1) for a in range(0, len(h), 192)])
    q = x[best]
    for dr in [0.04, 0.01]:
        step = (np.indices((9, 9)).reshape(2, -1).T - 4) * dr
        p = np.clip(q[:, None, :] + step[None, :, :], LO, HI)
        for a in range(0, len(h), 192):
            s = slice(a, a + 192)
            opt = np.real((steering_vector(plane(p[s], height)) * h[s, None, :]).sum(-1)).argmax(1)
            q[s] = p[s][np.arange(len(opt)), opt]
    return q


def extract(key, v):
    f = table_for(key)
    T = f.t.values
    src = f.tx.values
    s = np.floor(T).astype(int)
    elapsed = np.bincount(s)
    # At the end of each whole second, require all sources and at least one adjacent pair per source.
    n = len(elapsed) - 1
    cov = np.zeros((n + 1, 4, 4, 4, 4), np.complex128)
    count = np.zeros((n + 1, 4), int)
    prev = -np.ones(len(T), int)
    for i in range(4):
        where = np.flatnonzero(src == i)
        prev[where[1:]] = where[:-1]
    ok = (prev >= 0) & (s[prev] == s) & (T - T[prev] <= 0.200)
    # Compare each channel with the preceding packet from the SAME source.
    # Under a common complex scalar c the normalized squared overlap is invariant.
    share = np.empty(len(T))
    change = np.full(len(T), np.nan)
    total = np.empty(len(T))
    prev_x = np.zeros((4, M), np.complex64)
    start = 0
    for t, tx, p, r, h in usable_blocks(key):
        row = weighted(r, h)
        a = slice(start, start + len(t))
        assert np.array_equal(tx, src[a])
        power = np.sum(np.abs(row) ** 2, axis=-1, dtype=np.float64)
        total[a] = power
        z = covariances(row, tx, v)
        np.add.at(cov, (s[a], tx), z)
        np.add.at(count, (s[a], tx), 1)
        share[a] = np.trace(z, axis1=-2, axis2=-1).real.sum(-1) / power
        for i in range(4):
            indx = np.flatnonzero(tx == i)
            if len(indx) == 0:
                continue
            cur = row[indx]
            res = np.vstack([prev_x[i], cur[:-1]])
            prev_x[i] = cur[-1]
            corr = (cur * res.conj()).sum(-1, dtype=np.complex128)
            j = indx + start
            keep = ok[j]
            change[j[keep]] = 1 - np.abs(corr[keep]) ** 2 / (total[j[keep]] * total[prev[j[keep]]])
        start += len(t)
    assert start == len(f) and (np.isfinite(change) == ok).all()
    assert np.nanmin(change) >= -1e-5 and np.all((share > 0) & (share < 1.00001))
    g = pd.DataFrame(dict(sec=s, tx=src, share=share, change=change, db=f.rssi_db))
    a = (
        g.groupby(['sec', 'tx'])
        .agg(
            share=('share', 'median'),
            change=('change', 'median'),
            db=('db', 'std'),
            links=('change', 'size'),
            pairs=('change', 'count'),
        )
        .reset_index()
    )
    d = (
        a.groupby('sec')
        .agg(
            residual=('share', 'median'),
            decorrelation=('change', 'median'),
            rssi_sd=('db', 'median'),
            n_tx=('tx', 'size'),
            min_pairs=('pairs', 'min'),
            packets=('links', 'sum'),
        )
        .reindex(range(n))
    )
    d.index.name = 'sec'
    d['key'] = key
    d['all_tx'] = (count[:n] > 0).all(1)
    d['eligible'] = d.all_tx & (d.min_pairs >= 1)
    d['split'] = 'test'
    if key == 'empty':
        d['split'] = 'unused'
        d.loc[30:89, 'split'] = 'clutter'
        d.loc[120:479, 'split'] = 'threshold'
        if n > 560:
            d.loc[500 : n - 31, 'split'] = 'test'
        # Stress-test a solver with no null class. Are there plausible coordinates when nobody is present?
        vmask = (d.all_tx & (d.split == 'test')).to_numpy()
        R = (cov[:n][vmask] / count[:n][vmask, ..., None, None, None]).sum(1)
        q = beam(front(R))
        d.loc[vmask, ['ungated_x', 'ungated_y']] = q
    return d.reset_index()


def project():
    f, x = data('walk')
    v, explained, residual = basis(f, x)
    print('Dominant shares', explained[:, 0], 'residual', residual.max(), flush=True)
    c = per_packet(x, f.tx.values, v)
    del x
    pairs = list(paper_bins(f))
    t = f.t.to_numpy()
    p = f[['x', 'y', 'z']].to_numpy()
    center = np.stack([p[a:b].mean(0) for a, b in pairs])
    last = p[[b - 1 for a, b in pairs]]
    root = peaks(reduce_groups(f, c, pairs))
    g = pd.DataFrame(
        dict(
            first=[a for a, b in pairs],
            stop=[b for a, b in pairs],
            start_s=[t[a] for a, b in pairs],
            mean_s=[t[a:b].mean() for a, b in pairs],
            last_s=[t[b - 1] for a, b in pairs],
            x_mean_m=center[:, 0],
            y_mean_m=center[:, 1],
            x_last_m=last[:, 0],
            y_last_m=last[:, 1],
            z_plane_m=p[:, 2].mean(),
        )
    )
    for j, key in enumerate(['north', 'west', 'south', 'east']):
        g[key + '_phase'] = np.angle(root[:, j])
        g[key + '_radius'] = np.abs(root[:, j])
    g.to_csv(OUT / 'bearings.csv', index=False, float_format='%.12g')


def power():
    c = []
    t0 = None
    for t, tx, _, r, h in usable_blocks('empty'):
        if t0 is None:
            t0 = t[0]
        s = t - t0
        ok = (s >= 30) & (s < 90)
        if ok.any():
            c.append((tx[ok], weighted(r[ok], h[ok])))
        if s[-1] >= 90:
            break
    d = pd.DataFrame(dict(tx=np.concatenate([q[0] for q in c])))
    x = np.concatenate([q[1] for q in c])
    v = basis(d, x)[0]
    series = []
    for key in FILES:
        print('Processing', key, flush=True)
        u = extract(key, v)
        series.append(u[u.split.isin(['threshold', 'test'])])
    q = pd.concat(series, ignore_index=True)
    cols = 'key sec split eligible n_tx min_pairs packets residual decorrelation rssi_sd ungated_x ungated_y'.split()
    q[cols].to_csv(OUT / 'quiet.csv', index=False, float_format='%.12g')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python docs/passive_import.py DIRECTORY')
    initialize(sys.argv[1])
    project()
    power()
