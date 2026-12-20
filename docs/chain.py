"""Causal, delayed sensor fusion with a paired arrival-time control. Units SI."""
from pathlib import Path
import csv, json
from copy import deepcopy
import numpy as np
from scipy.spatial.transform import Rotation
from inertial import (Filter, E, G, TAG, TIP, ANCHORS, DT, INITIAL, ACC, GYR,
                      RANGE, BAW, BGW, exp, log, mv, T, hat)

ROOT = Path(__file__).parent
N, START, END, LAST, LEAD = 32, 150, 350, 420, 3
MODES = ['visible', 'ir', 'lighthouse', 'inertial', 'ranges', 'arrival', 'biased', 'gate']
# IR and Lighthouse are independent pose sources in this synthetic experiment.
POSE = [(2, 1, .004, .18), (4, 2, .007, .3)]
RADIO = (10, 5)
HPOSE = E[[0, 1, 2, 6, 7, 8]]


def movement(rate=1.):
    t = np.arange(LAST+LEAD+1) * DT * rate
    rot = Rotation.from_euler('ZXY', np.stack((.33*np.sin(3*t), .104*np.cos(4.2*t),
                                                .54*np.sin(2*t)), -1)).as_matrix()
    a = np.stack((-2.4*np.sin(2*t), .7*np.cos(1.8*t), -.94*np.sin(2.5*t)), -1)*rate**2
    v = np.array([1.2, 0., .376])*rate+np.vstack((np.zeros(3), np.cumsum(DT*a[:-1], axis=0)))
    p = np.array([4.8, 4.9, 1.5])+np.vstack((np.zeros(3), np.cumsum(
        DT*(v[:-1]+DT*a[:-1]/2), axis=0)))
    return p, rot, v, mv(T(rot), a-G), log(T(rot[:-1])@rot[1:])/DT


def hit(p, r):
    point = p+r@TIP
    axis = r[..., :, 1]
    assert np.all(axis[..., 1] > .65)
    q = point + axis*((10.-point[..., 1])/axis[..., 1])[..., None]
    return point, q[..., [0, 2]]


def run(stress=None):
    """With no argument, reproduce the original paired chain and write its outputs.
    A re-entry experiment can request the same propagation and packet history with
    a different motion rate, optical loss window, innovation draws and receipt jitter.
    In that mode the original files are never written.
    """
    if stress is None:
        root, rate, start, end, extra = 6319, 1., START, END, 0
        names = MODES
    else:
        root, rate, start, end, extra = stress
        names = ['biased','gate','ranges','inertial']
    jitter = np.random.default_rng(extra)
    p, rot, v, force, omega = movement(rate)
    tp, wall = hit(p, rot)
    assert np.all(wall > 0) and np.all(wall < [10, 3])
    rnd = np.stack([np.random.default_rng(seed).normal(size=(LAST+1, 33))
                    for seed in np.random.SeedSequence(root).spawn(N)], 1)
    seed = np.tile(np.arange(N), len(names))
    mode = np.repeat(names, N)
    n = len(mode)
    e = rnd[0, :, :15]*INITIAL
    ba, bg = e[:, 9:12].copy(), e[:, 12:].copy()
    am, wm = [None], [None]
    for k in range(1, LAST+1):
        z = rnd[k]
        am.append(force[k-1]+ba+ACC*z[:, :3])
        wm.append(omega[k-1]+bg+GYR*z[:, 3:6])
        ba += BAW*np.sqrt(DT)*z[:, 6:9]
        bg += BGW*np.sqrt(DT)*z[:, 9:12]
    f = Filter(p[0], v[0], rot[0], e[seed])
    naive = mode == 'arrival'
    history = {0: deepcopy(f)}
    arrived = [[] for _ in range(LAST+1)]
    updates = [[] for _ in range(LAST+1)]
    capture = np.full(LAST+1,-10000,dtype=int)
    for h, (period, lag) in enumerate([x[:2] for x in POSE]+[RADIO]):
        for s in range(period, LAST+1, period):
            blind = start <= s < end
            if h < 2:
                # Single-view controls retain one optical system during loss.
                valid = (~np.full(n, blind)) | (mode=='visible') | (mode==MODES[h+1])
            else:
                valid = np.full(n, blind) & np.isin(mode, MODES[4:])
            if not valid.any():
                continue
            now = s+lag+(int(jitter.integers(0,5)) if extra else 0)
            if now > LAST:
                continue
            arrived[now].append((h, s, valid))
            if h < 2:
                capture[now] = max(capture[now],s)
    quality, centre = [], []
    gate = mode == 'gate'
    corrupt = (mode == 'biased') | gate
    rows, metrics = [], []
    def step(f, j, k, rejected):
        f.predict(am[j][seed], wm[j][seed])
        for h, s, ids in sorted(updates[j], key=lambda row:row[0]):
            z = rnd[s, seed[ids]]
            if h < 2:
                _, _, sd, deg = POSE[h]
                sr = np.deg2rad(deg)
                u = 12+6*h
                y = np.hstack((p[s]+sd*z[:, u:u+3]-f.p[ids],
                               log(T(f.R[ids])@rot[s]@exp(sr*z[:, u+3:u+6]))))
                f.correct(ids, HPOSE, y, np.diag(np.repeat([sd**2, sr**2], 3)))
            else:
                for l, anchor in enumerate(ANCHORS):
                    d = np.linalg.norm(p[s]+rot[s]@TAG-anchor)
                    meas = d+RANGE*z[:, 24+l]+.45*corrupt[ids]*(l in (0, 4))
                    u = f.p[ids]+f.R[ids]@TAG-anchor
                    length = np.linalg.norm(u, axis=1)
                    H = np.zeros((len(ids), 1, 15))
                    H[:, 0, :3] = u/length[:, None]
                    H[:, :, 6:9] = -H[:, :, :3]@f.R[ids]@hat(TAG)
                    _, reject = f.correct(ids, H, (meas-length)[:, None],
                                          np.array([[RANGE**2]]), gate[ids])
                    if s+RADIO[1] == k:
                        rejected[ids] += reject

    # Keep each already-published estimate frozen. Recompute only the state used now.
    for k in range(1, LAST+1):
        earliest = k
        packets = np.zeros(n, int)
        for h, s, valid in arrived[k]:
            packets += valid*(1 << h)
            for at, subset in ((s, valid & ~naive), (k, valid & naive)):
                if subset.any():
                    updates[at].append((h, s, np.flatnonzero(subset)))
                    earliest = min(earliest, at)
        f = deepcopy(history[earliest-1])
        rejected = np.zeros(n, int)
        for j in range(earliest, k+1):
            step(f, j, k, rejected)
            history[j] = deepcopy(f)
        if stress is None and k in (155, 351, LAST):
            # Reference replay from time zero using only already received packets.
            check = Filter(p[0], v[0], rot[0], e[seed])
            scratch = np.zeros(n, int)
            for j in range(1, k+1):
                step(check, j, k, scratch)
            for key in ('p', 'v', 'R', 'ba', 'bg', 'P'):
                np.testing.assert_allclose(getattr(f, key), getattr(check, key),
                                           rtol=0, atol=1e-12)
            np.testing.assert_array_equal(rejected, scratch)
        history.pop(k-(10 if extra else 6), None)
        tip, spot = hit(f.p, f.R)
        future_r = f.R @ exp((wm[k][seed]-f.bg)*DT*LEAD)
        _, future = hit(f.p+DT*LEAD*f.v, future_r)
        def err(delta):return 1000*np.linalg.norm(delta, axis=-1)
        cols = np.column_stack([err(tip-tp[k]), err(spot-wall[k]), err(spot-wall[k+LEAD]),
                                err(future-wall[k+LEAD]), np.rad2deg(np.linalg.norm(
                                log(T(f.R)@rot[k]), axis=-1))])
        if stress is not None:
            # Linearized tip covariance with a local, right-multiplicative attitude error.
            H = np.broadcast_to(E[:3], (n, 3, 15)).copy()
            H[:,:,6:9] = -f.R@hat(TIP)
            quality.append(1000*np.sqrt(np.trace(H@f.P@T(H),axis1=1,axis2=2)))
            centre.append(err(f.p-p[k]))
        metrics.append(cols)
        rows.append(np.column_stack((np.full(n, k*10), packets, rejected, cols, tip, spot,
                                    future, f.R[:, :, 1]))[::N])
        assert np.all(np.isfinite(cols))
    m = np.array(metrics).reshape(LAST, len(names), N, 5)
    if stress is not None:
        age = 10*(np.arange(1,LAST+1)-np.maximum.accumulate(capture)[1:])
        shape = (LAST,len(names),N)
        return names, age, np.array(quality).reshape(shape), np.array(centre).reshape(shape), m[:,:,:,0], m[:,:,:,3]
    rows = np.array(rows).transpose(1, 0, 2)
    assert np.array_equal(rows[4, :, 1], rows[5, :, 1])
    np.testing.assert_allclose(m[:START-1, 0], m[:START-1, 4])
    np.testing.assert_allclose(m[:START+4, 3], m[:START+4, 4])
    assert rows[4, START-1, 1] == 2  # Last pre-gap Lighthouse sample arrives at 1.50 s.
    assert np.all(rows[4, START:END-1, 1] % 4 == 0)
    assert np.all(rows[4, START+4:END-1:10, 1] == 4)
    assert rows[4, END+3, 1] == 2
    assert np.all(rows[3, START:END-1, 1] == 0)
    assert rows[4, START+4, 1] == 4 and rows[4, END, 1] == 1
    blind = m[START-1:END-1]
    peak = blind.max(axis=0)
    summary = {}
    for j, name in enumerate(MODES):
        summary[name] = dict(median=np.median(peak[j], axis=0).tolist(),
                             worst=peak[j].max(axis=0).tolist(),
                             passes=int((peak[j,:,0]<=20).sum()),
                             trials=peak[j].tolist(),
                             forecastWins=int((peak[j,:,3]<peak[j,:,2]).sum()))
    t = np.arange(1, LAST+1)
    truth = np.column_stack((tp[t], wall[t], wall[t+LEAD], np.array(am[1:])[:,0],
                             np.array(wm[1:])[:,0], rot[t, :, 1]))
    fields = 't_ms fresh_mask rejected tip_mm wall_mm hold30_mm predict30_mm angle_deg px py pz u v u30 v30 dx dy dz'.split()
    ref = 'ref_px ref_py ref_pz ref_u ref_v future_u future_v fx fy fz wx wy wz ref_dx ref_dy ref_dz'.split()
    with (ROOT/'chain.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['mode']+fields+ref)
        for j, name in enumerate(MODES):
            for row, target in zip(rows[j],truth):
                out.writerow([name,*row.round(7),*target.round(7)])
    obj=dict(modes=MODES,fields=fields,ref=ref,truth=truth.round(7).tolist(),
             series=rows.round(7).tolist(),summary=summary)
    (ROOT/'chain.json').write_text(json.dumps(obj,allow_nan=False,separators=(',',':'))+'\n')
    for key,s in summary.items():
        print(key,np.round(s['median'],2),s['passes'],s['forecastWins'])
    print('paired range wins',int((peak[4,:,0]<peak[3,:,0]).sum()))
    print('first range',rows[4,154,:8],'first return',rows[4,350,:8])


if __name__=='__main__':
    run()
