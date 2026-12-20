"""One optional moving reference for the delayed room experiment.

Synthetic. Positions in m, local rotation vectors in rad, interval 10 ms.
No device data, head tracker or specific magnetic transmitter model.
"""
import csv
import json
from copy import deepcopy
from dataclasses import dataclass, asdict
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

from chain import movement, hit, HPOSE, POSE, START, END, LAST, RADIO
from inertial import (Filter, DT, INITIAL, ACC, GYR, BAW, BGW, E, I, TAG, TIP, ANCHORS, RANGE,
                      exp, log, T, mv, jr, hat)

DOC = Path(__file__).parent
DEG = np.pi/180
N = 64
IDS = np.arange(N)
K = np.arange(START, END, 4)
ORIGIN = START-1
FIELDS = ('centre_mm', 'tip_mm', 'angle_deg', 'direction_deg', 'wall_mm', 'bias_dps', 'rate_dps')


def length(x):
    return np.linalg.norm(x, axis=-1)


@dataclass(frozen=True)
class Design:
    name: str
    kind: str
    sigma: float = .5        # local rotation SD per axis, degrees
    slip: float = 0.         # unmodelled yaw in block frame, degrees
    shift: float = 0.        # unmodelled shift of observed block along X, mm
    skew: int = 0            # actual minus assumed block epoch, ticks
    last: int = END           # first unavailable capture
    lag: int = 2              # delivery lag, ticks
    prior: tuple = (0., 0.)   # block angle and gyro bias SD, degrees and degrees/s
    assumed: tuple = ()       # empty means use true prior


CASES = [
    Design('room', 'none'),
    Design('direct_axis', 'direct_angle'),
    Design('direct_pose', 'direct_full'),
    Design('registered_axis', 'angle'),
    Design('registered_pose', 'full'),
    Design('position_only', 'position'),
    Design('axis_010', 'angle', .10),
    Design('axis_025', 'angle', .25),
    Design('axis_100', 'angle', 1.),
    Design('axis_200', 'angle', 2.),
    Design('axis_slip', 'angle', slip=.5),
    Design('pose_slip', 'full', slip=.5),
    Design('pose_shift', 'full', shift=30),
    Design('pose_skew', 'full', skew=-1),
    Design('pose_half', 'full', last=250),
    Design('pose_common', 'full', last=START),
    Design('pose_60ms', 'full', lag=6),
    Design('coast', 'relative', prior=(.10, .05)),
    Design('loose', 'relative', prior=(.50, .25)),
    Design('optimistic', 'relative', prior=(.50, .25), assumed=(.01, .005))]


def signals():
    """Use the published hand motion and first 32 random streams, then extend to 64."""
    p, r, v, f, w = movement()
    z = np.stack([np.random.default_rng(s).normal(size=(LAST+1, 33))
                  for s in np.random.SeedSequence(6319).spawn(N)], axis=1)
    initial = z[0, :, :15]*INITIAL
    ba, bg = initial[:, 9:12].copy(), initial[:, 12:].copy()
    unfiltered = {}
    # At the first scored deadline the final two optical measurements
    # from tick 148 have both arrived. No intermediate score is overwritten.
    reference = Filter(p[0], v[0], r[0], initial)
    for t in range(1, END):
        am = f[t-1] + ba + ACC*z[t, :, :3]
        wm = w[t-1] + bg + GYR*z[t, :, 3:6]
        ba += BAW*np.sqrt(DT)*z[t, :, 6:9]
        bg += BGW*np.sqrt(DT)*z[t, :, 9:12]
        if t >= START:
            ranges = length(p[t]+r[t]@TAG-ANCHORS) + RANGE*z[t, :, 24:]
            unfiltered[t] = am, wm, ba.copy(), bg.copy(), ranges
            continue
        reference.predict(am, wm)
        for stream, (step, lag, sd, ang) in enumerate(POSE):
            if t % step:
                continue
            assert t+lag <= START
            raw = z[t, :, 12+stream*6:18+stream*6]
            error = np.c_[p[t]+sd*raw[:, :3]-reference.p,
                          log(T(reference.R)@r[t]@exp(ang*DEG*raw[:, 3:]))]
            reference.correct(IDS, HPOSE, error, np.diag(np.repeat([sd, ang*DEG], 3)**2))

    t = np.arange(len(p))*DT
    b = np.c_[4.8+.385*np.sin(2*t-.2), 4.665-.095*np.cos(1.8*t), 1.35+.035*np.sin(2*t)]
    u = Rotation.from_euler('ZXY', np.c_[.29*np.sin(3.4*t+.2), .047*np.sin(2*t), .08*np.cos(2.7*t)]).as_matrix()
    d, a = mv(T(u), p-b), T(u)@r
    np.testing.assert_allclose(mv(u, d)+b, p, atol=1e-12, rtol=0)
    np.testing.assert_allclose(u@a, r, atol=1e-12, rtol=0)
    assert length(d[K]).min() > .46 and length(d[K]).max() < .61
    # Translation of both trajectories leaves B-to-H poses unchanged.
    shift = np.array([.15, 0., 0.])
    np.testing.assert_allclose(mv(T(u), (p+shift)-(b+shift)), d, atol=1e-12, rtol=0)
    wall = hit(p[K], r[K])[1]
    shifted = hit(p[K]+shift, r[K])[1]
    assert np.all((shifted >= 0) & (shifted <= [10, 3]))
    np.testing.assert_allclose(length(shifted-wall), .15, atol=1e-12, rtol=0)
    block_noise = np.random.default_rng(192745).normal(size=(len(K), N, 12))
    gyro_noise = np.random.default_rng(192747).normal(size=(END, N, 6))
    return reference, unfiltered, (p, r, v, w), (b, u, d, a), block_noise, gyro_noise


def measurements(case, data):
    _, _, (p, r, _, _), (b, u, d, a), noise, _ = data
    scale = np.repeat([.004, .18*DEG, .005, case.sigma*DEG], 3)
    observations = {}
    for j, k in enumerate(K):
        if case.kind == 'none' or k >= case.last:
            continue
        e = noise[j]*scale
        rel = a[k]@exp(e[:, 9:])
        if case.kind == 'relative':
            observations[k] = (None, rel, (case.sigma*DEG)**2*I)
            continue
        if case.kind.startswith('direct'):
            obs = p[k]+e[:, :3], r[k]@exp(e[:, 3:6]), np.diag(scale[:6]**2)
        else:
            i = k+case.skew
            block = b[i]+e[:, :3]+[case.shift/1000, 0., 0.]
            frame = u[i]@exp(e[:, 3:6])@exp(np.array([0., 0., DEG*case.slip]))
            reach = d[k]+e[:, 6:9]
            # Jacobian of the composed position and right attitude errors with
            # respect to block and local position and right attitude errors.
            J = np.zeros((N, 6, 12))
            J[:, :3, :3] = I
            J[:, :3, 3:6] = -frame@hat(reach)
            J[:, :3, 6:9] = frame
            J[:, 3:, 3:6] = T(rel)
            J[:, 3:, 9:] = I
            Q = (J*scale**2)@T(J)
            obs = block+mv(frame, reach), frame@rel, Q
        observations[k] = obs
    return observations


class Pair:
    """Hand state and optional 6-state block, including all cross covariances."""
    def __init__(self, case, data):
        ref, _, _, (_, u, _, _), _, noise = data
        self.h = deepcopy(ref)
        self.extended = case.kind == 'relative'
        self.n = 21 if self.extended else 15
        if not self.extended:
            return
        sd = np.repeat(case.prior, 3)*DEG
        assumed = np.repeat(case.assumed or case.prior, 3)*DEG
        self.U = u[ORIGIN]@exp(-sd[:3]*noise[ORIGIN, :, :3])
        self.bias = np.zeros((N, 3))
        self.Q = np.broadcast_to(np.diag(assumed**2), (N, 6, 6))
        self.cross = np.zeros((N, 15, 6))

    def predict(self, am, wm, gyro):
        h = self.h
        if self.extended:
            # Cross-covariance follows both independent inertial propagations.
            F = np.broadcast_to(E, h.P.shape).copy()
            F[:, :3, 3:6] = DT*I
            F[:, 3:6, 6:9] = -h.R@hat(am-h.ba)*DT
            F[:, 3:6, 9:12] = -h.R*DT
            F[:, :3, 6:12] = .5*DT*F[:, 3:6, 6:12]
            F[:, 6:9, 6:9] = exp((h.bg-wm)*DT)
            F[:, 6:9, 12:] = -jr((wm-h.bg)*DT)*DT
            d = (gyro-self.bias)*DT
            M = np.broadcast_to(np.eye(6), self.Q.shape).copy()
            M[:, :3, :3] = exp(-d)
            M[:, :3, 3:] = -jr(d)*DT
            self.U = self.U@T(M[:, :3, :3])
            self.cross = F@self.cross@T(M)
            self.Q = M@self.Q@T(M)
            self.Q[:, :3, :3] += GYR**2*M[:, :3, 3:]@T(M[:, :3, 3:])
            self.Q[:, 3:, 3:] += BGW**2*DT*I
        h.predict(am, wm)

    def correct(self, H, y, V, L=None):
        h = self.h
        if not self.extended:
            h.correct(IDS, H, y, V)
            return
        H = np.broadcast_to(H, (N, y.shape[1], 15))
        L = np.zeros((N, y.shape[1], 6)) if L is None else L
        J = np.concatenate((H, L), axis=2)
        P = np.concatenate((np.concatenate((h.P, self.cross), axis=2),
                            np.concatenate((T(self.cross), self.Q), axis=2)), axis=1)
        Z = P@T(J)
        gain = T(np.linalg.solve(J@Z+V, T(Z)))
        delta = mv(gain, y)
        h.p += delta[:, :3]
        h.v += delta[:, 3:6]
        h.R = h.R@exp(delta[:, 6:9])
        h.ba += delta[:, 9:12]
        h.bg += delta[:, 12:15]
        self.U = self.U@exp(delta[:, 15:18])
        self.bias += delta[:, 18:]
        A = np.eye(self.n)-gain@J
        P = A@P@T(A)+gain@V@T(gain)
        reset = np.broadcast_to(np.eye(self.n), P.shape).copy()
        for j in (6, 15):
            reset[:, j:j+3, j:j+3] = jr(delta[:, j:j+3])
        P = reset@P@T(reset)
        P = (P+T(P))*.5
        h.P, self.cross, self.Q = P[:, :15, :15], P[:, :15, 15:], P[:, 15:, 15:]

    def radio(self, ranges):
        for j, anchor in enumerate(ANCHORS):
            u = self.h.p+self.h.R@TAG-anchor
            d = length(u)
            H = np.zeros((N, 1, 15))
            H[:, 0, :3] = u/d[:, None]
            H[:, :, 6:9] = -H[:, :, :3]@self.h.R@hat(TAG)
            self.correct(H, (ranges[:, j]-d)[:, None], np.eye(1)*RANGE**2)

    def observe(self, case, obs):
        p, r, cov = obs
        if self.extended:
            a = T(self.U)@self.h.R
            L = np.zeros((N, 3, 6))
            L[:, :, :3] = -T(a)
            self.correct(HPOSE[3:], log(T(a)@r), cov, L)
            return
        s = slice(3, 6) if case.kind.endswith('angle') else slice(0, 3) if case.kind == 'position' else slice(0, 6)
        y = np.c_[p-self.h.p, log(T(self.h.R)@r)]
        self.correct(HPOSE[s], y[:, s], cov[..., s, s])


def estimate(case, data):
    _, inputs, (p, r, v, w), (_, u, _, _), _, noise = data
    obs = measurements(case, data)
    gyro = [None]*END
    if case.kind == 'relative':
        bias = case.prior[1]*DEG*noise[ORIGIN, :, 3:]
        for t in range(START, END):
            gyro[t] = log(u[t-1].T@u[t])/DT + bias + GYR*noise[t, :, :3]
            bias = bias+BGW*np.sqrt(DT)*noise[t, :, 3:]
    buffer = {ORIGIN: Pair(case, data)}
    scored = []
    for now in range(START, END):
        at = now
        if (now-RADIO[1]) % RADIO[0] == 0 and now-RADIO[1] >= START:
            at = now-RADIO[1]
        if now-case.lag in obs:
            at = min(at, now-case.lag)
        state = deepcopy(buffer[at-1])
        for t in range(at, now+1):
            am, wm, ba, bg, ranges = inputs[t]
            state.predict(am, wm, gyro[t])
            if t % RADIO[0] == 0 and t+RADIO[1] <= now:
                state.radio(ranges)
            if t in obs and t+case.lag <= now:
                state.observe(case, obs[t])
            buffer[t] = deepcopy(state)
        buffer.pop(now-max(case.lag, RADIO[1])-1, None)
        h = state.h
        tip, point = hit(h.p, h.R)
        ref, wall = hit(p[now], r[now])
        assert ((point > 0) & (point < [10, 3])).all()
        d, x = h.R[:, :, 1], r[now, :, 1]
        angle = log(T(h.R)@r[now])
        direction = np.arctan2(length(np.cross(d, x)), d@x)
        scored.append(np.stack([1000*length(h.p-p[now]), 1000*length(tip-ref),
                                length(angle)/DEG, direction/DEG, 1000*length(point-wall),
                                length(h.bg-bg)/DEG, length(wm-h.bg-w[now-1])/DEG], axis=1))
    err = np.c_[p[now]-h.p, v[now]-h.v, angle, ba-h.ba, bg-h.bg]
    assert np.linalg.eigvalsh(h.P).min() > 0
    nees = np.sum(err*np.linalg.solve(h.P, err[..., None])[..., 0], axis=1)
    return np.stack(scored), nees, int(sum(t+case.lag < END for t in obs))


def save(name, rows):
    with (DOC/(name+'.csv')).open('w', newline='') as file:
        w = csv.DictWriter(file, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def run():
    data = signals()
    control = None
    trials, summary, graph = [], [], {}
    bs = np.random.default_rng(192746).integers(0, N, size=(20000, N))
    for case in CASES:
        scores, nees, received = estimate(case, data)
        assert scores.shape == (200, N, len(FIELDS)) and np.isfinite(scores).all()
        if case.name == 'room':
            control = scores.copy()
        if case.name == 'pose_common':
            np.testing.assert_array_equal(control, scores)
        maxima = scores.max(axis=0)
        maxima[:, 5] = scores[-1, :, 5]
        maxima[:, 6] = np.sqrt(np.mean(scores[..., 6]**2, axis=0))
        for j, row in enumerate(maxima):
            trials.append(dict(case=case.name, draw=j, **{k:round(float(v), 9) for k, v in zip(FIELDS, row)},
                               nees=round(float(nees[j]), 8)))
        m = dict(case=case.name, receipts=received,
                 **{k:round(float(v), 7) for k,v in zip(FIELDS, np.median(maxima, axis=0))},
                 centre20=int(sum(maxima[:, 0] <= 20)), tip20=int(sum(maxima[:, 1] <= 20)),
                 wall50=int(sum(maxima[:, 4] <= 50)), nees=round(float(nees.mean()), 6))
        for col, name in [(3, 'direction'), (4, 'wall')]:
            d = maxima[:, col]-control[..., col].max(axis=0)
            lo, hi = np.percentile(np.median(d[bs], axis=1), [2.5, 97.5])
            m.update({name+'_delta': round(float(np.median(d)), 7), name+'_lo':round(float(lo), 7),
                      name+'_hi':round(float(hi), 7), name+'_wins':int(sum(d < 0))})
        summary.append(m)
        graph[case.name] = dict(config=asdict(case), summary=m, series=np.median(scores, axis=1).round(6).tolist())
        print(case.name, m['tip_mm'], m['direction_deg'], m['wall_mm'], m['wall_delta'], m['wall_lo'], m['wall_hi'], flush=True)
    save('bridge', summary)
    save('bridge-trials', trials)
    (DOC/'bridge.json').write_text(json.dumps(graph, separators=(',', ':'), allow_nan=False)+'\n')


if __name__ == '__main__':
    run()
