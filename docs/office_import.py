"""Regenerate the two office controls from the public archives.

python docs/office_import.py wallhack1.8k.zip zycty7ksky-1.zip
Both archives and the adapted summaries in links-csi.csv / schedule.csv are CC BY 4.0.
J. Strohmayer and M. Kampel (2024), Wallhack1.8k, doi:10.5281/zenodo.13950918.
S. Dubal, S. Vispute, A. Deshmane and G. Ghumare (2026), ESP32 presence, doi:10.17632/zycty7ksky.1.
Re-window, hold out in time or by recording, train new baselines and score negative controls.
No radio identifiers, device addresses, absolute dates or raw participant records exported.
"""

from pathlib import Path
import hashlib
import io
import sys
import zipfile

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).parent
ARCHIVES = [
    '68ab4888ae9b5eb2752e88a43aa1394349800a66e33c8aa1a469737bb2d5f9ca',
    '0065711b4729c107cf6a33a7766df2b8d6069f61bd8154bb8822cc839e74bd0d',
]
SEED = 12701


def norm(a):
    return np.linalg.norm(a, axis=-1)


def tree():
    return ExtraTreesClassifier(
        n_estimators=128,
        min_samples_leaf=2,
        max_features='sqrt',
        class_weight='balanced',
        n_jobs=1,
        random_state=SEED,
    )


SUB = np.r_[6:32, 33:59]
NAMES = {0: 'empty', 1: 'walk', 2: 'walk_wave'}
GROUPS = ['LB', 'LP', 'NB', 'NP']


def elapsed(ticks):
    ticks = np.asarray(ticks, dtype=np.int64)
    d = np.diff(ticks)
    d = np.where(d < -(2**31), d + 2**32, d)
    if not ((d > 0) & (d < 10**6)).all():
        raise ValueError('unexplained receiver discontinuity')
    return np.r_[0, d.cumsum()] * 1.0e-6


def decode(z, f):
    parts = f.split('/')
    scene, antenna = parts[1:3]
    group = scene[0] + antenna[0]
    fn = Path(f).stem
    label = int(fn.startswith('w')) + int(fn.startswith('ww'))
    zone = int(fn[-1]) if label else 0
    assert group in GROUPS and fn in ['b1'] + [
        'w' * i + str(j) for i in range(1, 3) for j in range(1, 6)
    ]
    keep = [
        'rssi',
        'local_timestamp',
        'len',
        'rx_state',
        'first_word',
        'data',
        'class',
        'x',
        'y',
        'z',
    ]
    x = pd.read_csv(z.open(f), usecols=keep)
    assert x['class'].eq(label).all() and x[['x', 'y', 'z']].eq(0).all().all()
    # Only the 52 legacy subcarriers in the dataset specification. Ignore the first four bytes.
    t = elapsed(x.local_timestamp)
    assert t[0] == 0 and (np.diff(t) > 0).all(), f
    valid = (x.rx_state.eq(0) & x['len'].eq(256)).to_numpy()
    declared = np.array(
        [s.startswith('[') and s.endswith(']') and s.count(',') == 255 for s in x.data]
    )
    valid = valid & declared
    packets = x.data[valid]
    h = np.fromstring(','.join(u[1:-1] for u in packets), sep=',', dtype=np.int16)
    assert h.size == len(packets) * 256
    iq = h.reshape(len(packets), 128, 2)[:, SUB, :].astype(float)
    mag = norm(iq)
    nonzero = (mag**2).sum(axis=1) > 0
    t0 = t[valid][nonzero]
    y = mag[nonzero]
    r = x.rssi.to_numpy()[valid][nonzero].astype(float)
    meta = dict(
        group=group,
        scene=scene,
        antenna=antenna,
        source=fn,
        zone=zone,
        action=NAMES[label],
        category=label,
        frames=len(x),
        bad_payload=int((~declared).sum()),
        rollovers=int(sum(np.diff(x.local_timestamp) < 0)),
        usable=len(t0),
        duration_s=t[-1],
        median_dt_ms=np.median(np.diff(t0)) * 1000,
        gaps25ms=int(sum(np.diff(t0) > 0.025)),
        gap_max_s=np.diff(t0).max(),
        first_word=int(sum(x.first_word != 0)),
    )
    return t0, y, r, meta


def cuts(t, width, period=0.01):
    # Windows represent all complete elapsed intervals, including bad ones, relative to the first packet.
    n = int(np.floor((t[-1] + period) / width))
    idx = np.searchsorted(t, np.arange(n + 1) * width, side='left')
    return idx[:-1], idx[1:]


def packet_features(mag, r):
    """All features use only this window. Remove common packet gain before comparing subcarriers."""
    rms = np.sqrt(np.mean(mag * mag, axis=1))
    u = mag / np.maximum(rms[:, None], 1.0e-8)
    delta = np.diff(u, axis=0)
    spread = np.sqrt(u.var(axis=0).mean())
    ds = np.sqrt(np.mean(delta * delta, axis=1))
    lag5 = np.sqrt(np.mean((u[5:] - u[:-5]) ** 2, axis=1))
    return [
        np.std(r),
        np.std(rms) / np.mean(rms),
        np.median(mag.std(axis=0)),
        spread,
        np.median(ds),
        np.median(lag5),
        np.median(lag5) / max(1.0e-8, np.median(ds)),
        np.quantile(ds, 0.9),
        np.quantile(np.abs(r - np.median(r)), 0.9),
        np.median(u.std(axis=0)),
        np.quantile(u.std(axis=0), 0.85),
        np.median(np.abs(u - np.median(u, axis=0))),
    ]


FEATURES = 'rssi_std gain_cv raw_sd spread diff1 diff5 ratio step90 rssi90 mid_sd high_sd mad'.split()


def windows(t, mag, r, meta, w):
    out = []
    lo, hi = cuts(t, w)
    for k, (a, b) in enumerate(zip(lo, hi)):
        n = b - a
        dt = np.diff(np.r_[k * w, t[a:b], (k + 1) * w]).max()
        ok = n >= int(np.ceil(0.8 * w * 100)) and dt <= min(0.125, w / 2) + 1e-9
        row = dict(
            group=meta['group'],
            source=meta['source'],
            category=meta['category'],
            zone=meta['zone'],
            width_s=w,
            block=k,
            time_s=(k + 1) * w,
            first=a,
            past=b,
            count=n,
            worst_gap_ms=1000 * dt,
            available=ok,
        )
        if ok:
            row.update(zip(FEATURES, packet_features(mag[a:b], r[a:b])))
        out.append(row)
    return out


def load(FILE):

    with zipfile.ZipFile(FILE) as z:
        pick = lambda s: pd.read_csv(z.open(next(k for k in z.namelist() if k.endswith(s))))
        d = pick('merged_clean.csv')
        a = pick('merged.csv')
    assert a['len'].eq(0).all() and a.drop(columns='len').equals(d)
    assert d.receiver_id.nunique() == d.channel.nunique() == 1 and d.local_timestamp.eq(0).all()
    p = pd.to_datetime(d.pc_time, format='ISO8601')
    assert p.is_monotonic_increasing and not p.duplicated().any()
    s = pd.factorize(d.session_id)[0]
    t = (p - p.groupby(s).transform('min')).dt.total_seconds()
    assert d.csi_data.str.count(',').eq(383).all()
    x = np.fromstring(','.join(q[1:-1] for q in d.csi_data), sep=',', dtype=np.float64).reshape(
        len(d), 384
    )
    assert np.all(norm(x) > 0)
    print(
        'payload range',
        x.min(),
        x.max(),
        'rows outside int8',
        np.any((x > 127) | (x < -128), axis=1).sum(),
    )
    return d[['label', 'interval_id', 'rssi']].assign(session=s + 1, sec=t), x


def summaries(d, x):
    rows = []
    for s, a in d.groupby('session'):
        t = a.sec.to_numpy()
        for i in range(int(t[-1])):
            b = a[(a.sec >= i) & (a.sec < i + 1)]
            gap = np.max(np.diff(np.r_[i, b.sec, i + 1]))
            label = b.label.iloc[0] if len(b) and b.label.nunique() == 1 else 'mixed'
            row = dict(
                session=s,
                second=i,
                t_end=i + 1,
                label=label,
                n=len(b),
                max_gap_ms=gap * 1000,
                ready=(len(b) >= 8 and gap <= 0.25),
                segment=b.interval_id.iloc[0] if b.interval_id.nunique() == 1 else -1,
            )
            if row['ready']:
                y = x[b.index]
                gain = norm(y)
                u = y / gain[:, None]
                # No documented byte layout for this release. Use the full 384-dimensional vector.
                # Sign-invariant, scale-invariant features with no IQ or subcarrier assumption.
                h = np.abs(u)
                rms = np.linalg.norm(h - h.mean(0), axis=1)
                corr = np.abs(u[1:] * u[:-1]).sum(1)
                row.update(
                    rssi=b.rssi.mean(),
                    rssi_sd=b.rssi.std(ddof=0),
                    gain=np.log(gain).mean(),
                    fluct=np.log(gain).std(),
                    spread=float(norm(h.std(0))),
                    change=np.median(1 - corr),
                    tail=np.quantile(1 - corr, 0.9),
                    concentration=np.median((h**4).sum(1)),
                    rms90=np.quantile(rms, 0.9),
                    rms50=np.median(rms),
                    **{f'a{k}': v for k, v in enumerate(h.mean(0))},
                )
            rows.append(row)
    return pd.DataFrame(rows)


def office(file):
    samples = []
    logs = []
    with zipfile.ZipFile(file) as z:
        for name in sorted(z.namelist()):
            if not name.endswith('.csv') or 'spectrograms/' in name:
                continue
            t, m, r, record = decode(z, name)
            samples.extend(windows(t, m, r, record, 1.0))
            logs.append(record)
    assert len(logs) == 44 and sum(d['frames'] for d in logs) == 737281
    data = pd.DataFrame(samples)
    assert len(data) == 7543 and data.available.sum() == 7535
    # The public table uses the same precision as the numerical feature export.
    d = pd.read_csv(io.StringIO(data.to_csv(index=False, float_format='%.12g')))
    size = d.groupby(['group', 'source']).block.transform('size')
    early = d[(d.block + 1 <= size * 0.55) & d.available]
    late = d[d.block >= size * 0.60]
    assert set(early.index).isdisjoint(late.index)
    out = []

    def upper(x):
        return np.quantile(x, 0.99, method='higher')

    for source in GROUPS:
        train = early[early.group == source]
        model = tree().fit(train[FEATURES], train.category.gt(0).astype(int))
        for target in GROUPS:
            if source == target:
                continue
            test = late[late.group == target].sort_values(['source', 'block'])
            cal = early[(early.group == target) & (early.category == 0) & (early.block < 120)]
            assert 119 <= len(cal) <= 120
            for name in ['tree', 'ratio']:
                if name == 'tree':
                    score = model.predict_proba(test[test.available][FEATURES])[:, 1]
                    cuts = [0.5, upper(model.predict_proba(cal[FEATURES])[:, 1])]
                else:
                    score = test[test.available].ratio.to_numpy()
                    cuts = [upper(train[train.category == 0].ratio), upper(cal.ratio)]
                motion = test.category.to_numpy() > 0
                ok = test.available.to_numpy()
                for local, cut in enumerate(cuts):
                    hit = np.zeros(len(test), bool)
                    hit[ok] = score > cut
                    false = hit & ~motion
                    starts = false & ~(
                        np.r_[False, false[:-1]] & (np.diff(test.block.to_numpy(), prepend=-2) == 1)
                    )
                    out.append(
                        dict(
                            train=source,
                            target=target,
                            method=name,
                            condition=['source', 'local'][local],
                            threshold=cut,
                            n_cal=len(cal) if local else 0,
                            empty=sum(~motion),
                            motion=sum(motion),
                            empty_ok=sum(ok & ~motion),
                            motion_ok=sum(ok & motion),
                            fp=false.sum(),
                            tp=sum(hit & motion),
                            fp_starts=starts.sum(),
                        )
                    )
    pd.DataFrame(out).to_csv(ROOT / 'links-csi.csv', index=False, float_format='%.12g')


def schedule(file):
    f, X = load(file)
    g = summaries(f, X)
    assert len(g) == 994 and g.ready.all()
    assert g.label.value_counts()['mixed'] == 23 and g.label.value_counts()['unlabeled'] == 133
    levels = {'empty': 0, 'present': 1, 'moving': 2}
    features = ['fluct', 'spread', 'change', 'tail', 'concentration', 'rms90', 'rms50']
    rows = []
    for train in [1, 2]:
        u = g[(g.session == train) & g.label.isin(levels)]
        clock = DecisionTreeClassifier(random_state=SEED).fit(u[['second']], u.label)
        model = tree().fit(u[features], u.label)
        for target in [3 - train, 3]:
            t = g[g.session == target]
            keep = t.label.isin(levels)
            y = t[keep]
            p = pd.DataFrame(
                dict(
                    train=train,
                    target=target,
                    second=y.second,
                    label=y.label.map(levels),
                    time_only=[levels[a] for a in clock.predict(y[['second']])],
                    change=[levels[a] for a in model.predict(y[features])],
                )
            )
            rows.append(p)
    result = pd.concat(rows, ignore_index=True)
    assert len(result) == 850
    result.to_csv(ROOT / 'schedule.csv', index=False)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    for name, digest in zip(sys.argv[1:], ARCHIVES):
        with open(name, 'rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError('Unexpected release')
    office(sys.argv[1])
    schedule(sys.argv[2])
