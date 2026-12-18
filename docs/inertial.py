"""Reproduce the paired inertial and range experiment. See inertial.md for assumptions."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import chi2

DT, START, SEEDS = 0.01, 150, 32
DURATIONS = (25, 200)                   # 100 Hz ticks
MODES = ("imu", "clean", "biased", "gated", "mismatch", "robust")
STEPS = START + max(DURATIONS) + 35
G = np.array([0., 0., -9.80665])
TIP, TAG = np.array([0., .18, 0.]), np.array([0., -.08, 0.])
ANCHORS = np.array([[x, y, z] for z in (2.75, .65)
                    for x, y in ((.6, .6), (9.4, .6), (9.4, 9.4), (.6, 9.4))]
                   + [[5., 5., 2.9]])
# Standard deviations per sample, then bias random walks per sqrt(s).
ACC, GYR, BAW, BGW = .060, .006, .004, .0005
CAM_P, CAM_R, RANGE = .004, np.deg2rad(.18), .060
INITIAL = np.repeat([.008, .035, .018, .055, .004], 3)
E = np.eye(15)
I = np.eye(3)


def T(x):
    return x.swapaxes(-1, -2)


def mv(A, x):
    return (A @ x[..., None])[..., 0]


def hat(v):
    x, y, z = np.moveaxis(v, -1, 0)
    o = np.zeros_like(x)
    return np.stack((o, -z, y, z, o, -x, -y, x, o), -1).reshape(v.shape[:-1]+(3, 3))


def exp(v):
    return Rotation.from_rotvec(v).as_matrix()


def log(R):
    return Rotation.from_matrix(R).as_rotvec()


def jr(v):
    """Right Jacobian of the SO(3) exponential map."""
    H = hat(v)
    a = np.linalg.norm(v, axis=-1)[..., None, None]
    b = .5 * np.sinc(a / (2*np.pi))**2
    c = np.where(a < 1e-4, 1/6 - a*a/120, (a - np.sin(a)) / np.maximum(a**3, 1e-30))
    return I - b * H + c * (H @ H)


def path():
    """Exact discrete truth. The sensor is simulated at the IMU origin."""
    t = np.arange(STEPS)*DT
    R = Rotation.from_euler('ZXY', np.stack((.52*np.sin(2*t), .25*np.cos(3*t),
                                              .86*np.sin(3.2*t)), -1)).as_matrix()
    w = log(T(R[:-1]) @ R[1:]) / DT
    a = np.stack((-1.4*np.sin(1.4*t), .85*np.cos(1.8*t), -1.2*np.sin(2.5*t)), -1)
    v = np.array([1., 0., .48]) + np.vstack((np.zeros(3), np.cumsum(a[:-1]*DT, axis=0)))
    p = np.array([4.4, 4., 1.5]) + np.vstack((np.zeros(3), np.cumsum(
        DT * (v[:-1] + .5*DT*a[:-1]), axis=0)))
    assert np.all((p > .3) & (p < np.array([9.7, 9.7, 2.7])))
    return p, v, R, mv(T(R), a-G), w


class Filter:
    """Each batch member has its own nominal state and 15 by 15 covariance."""
    def __init__(self, p, v, R, e):
        self.p, self.v = p-e[:, :3], v-e[:, 3:6]
        self.R = R @ exp(-e[:, 6:9])
        self.ba, self.bg = np.zeros_like(self.p), np.zeros_like(self.p)
        self.P = np.broadcast_to(np.diag(INITIAL**2), (len(e), 15, 15)).copy()

    def predict(self, am, wm):
        a, d = am-self.ba, (wm-self.bg)*DT
        A = mv(self.R, a)+G
        # F contains the coupling of tilt and specific force, including gravity.
        F = np.broadcast_to(E, self.P.shape).copy()
        F[:, :3, 3:6] = DT*I
        F[:, 3:6, 6:9] = -self.R @ hat(a)*DT
        F[:, 3:6, 9:12] = -self.R*DT
        F[:, :3, 6:12] = .5*DT*F[:, 3:6, 6:12]
        F[:, 6:9, 6:9] = exp(-d)
        F[:, 6:9, 12:15] = -jr(d)*DT
        P = F @ self.P @ T(F)
        # Discrete Q. The same accelerometer error drives position and velocity.
        q = (DT*ACC)**2
        P[:, :3, :3] += .25*DT**2*q*I
        P[:, :3, 3:6] += .5*DT*q*I
        P[:, 3:6, :3] += .5*DT*q*I
        P[:, 3:6, 3:6] += q*I
        J = F[:, 6:9, 12:15]
        P[:, 6:9, 6:9] += (GYR**2)*(J @ T(J))
        P[:, 9:12, 9:12] += BAW**2*DT*I
        P[:, 12:, 12:] += BGW**2*DT*I
        self.P = P
        self.p += DT * (self.v + .5*DT*A)
        self.v += DT*A
        self.R = self.R @ T(F[:, 6:9, 6:9])

    def correct(self, ids, H, y, V, gate=False, robust=None):
        P = self.P[ids]
        C = P @ T(H)
        S = H @ C + V
        nis = np.sum(y * np.linalg.solve(S, y[..., None])[..., 0], axis=1)
        if robust is not None:
            # One Cauchy reweighting step for scalar ranges. Keep pre-gate NIS.
            V = V * np.where(robust, 1 + nis/2.0**2, 1.)[:, None, None]
            S = H @ C + V
        K = T(np.linalg.solve(S, T(C)))
        reject = (nis > 9) & gate
        K[reject] = 0.
        dx = mv(K, y)
        A = E-K @ H
        P = A @ P @ T(A) + K @ V @ T(K)   # Joseph update
        self.p[ids] += dx[:, :3]
        self.v[ids] += dx[:, 3:6]
        self.R[ids] = self.R[ids] @ exp(dx[:, 6:9])
        self.ba[ids] += dx[:, 9:12]
        self.bg[ids] += dx[:, 12:]
        U = np.broadcast_to(E, P.shape).copy()
        U[:, 6:9, 6:9] = jr(dx[:, 6:9])
        P = U @ P @ T(U)
        self.P[ids] = (P+T(P))/2
        return nis, reject


def check_jacobians():
    """Finite differences of the two rigid offsets and the propagation Jacobian."""
    eps = 1e-6
    p, v, R, force, w = path()
    k = START
    for offset in (TAG, TIP):
        J = -R[k] @ hat(offset)
        step = R[k] @ (exp(I*eps)-exp(-I*eps)) @ offset / (2*eps)
        np.testing.assert_allclose(step.T, J, atol=1e-9)
        u = p[k]+R[k] @ offset-ANCHORS
        U = u / np.linalg.norm(u, axis=1, keepdims=True)
        s = np.linalg.norm(u[:, None]+eps*step, axis=-1)
        m = np.linalg.norm(u[:, None]-eps*step, axis=-1)
        np.testing.assert_allclose((s-m)/(2*eps), U @ J, atol=2e-9)
    f = Filter(p[k], v[k], R[k], np.zeros((1,15)))
    def propagate(x):
        est = Filter(p[k], v[k], R[k], -x)
        est.ba, est.bg = x[:, 9:12], x[:, 12:]
        est.predict(force[k], w[k])
        return np.hstack((est.p-p[k+1], est.v-v[k+1],
                          log(R[k+1].T @ est.R), est.ba, est.bg))
    F = ((propagate(E*eps)-propagate(-E*eps))/(2*eps)).T
    P0 = f.P[0].copy()
    f.predict(force[k], w[k])
    q = Filter(p[k], v[k], R[k], np.zeros((1,15)))
    q.P *= 0.
    q.predict(force[k], w[k])
    np.testing.assert_allclose(f.P[0]-q.P[0], F @ P0 @ F.T, atol=1e-11)
    np.testing.assert_allclose(propagate(np.zeros((1,15))), 0., atol=1e-12)


def experiment():
    p, v, R, force, w = path()
    # Use a separate noise stream per seed. All comparisons replay identical draws.
    noise = np.stack([np.random.default_rng(s).standard_normal((STEPS, 27))
                      for s in np.random.SeedSequence(271828).spawn(SEEDS)], 1)
    cases = [(d, mode) for d in DURATIONS for mode in MODES]
    lengths, modes = map(lambda z: np.repeat(z, SEEDS), zip(*cases))
    n = len(modes)
    seed = np.arange(n) % SEEDS
    e = noise[0, seed, :15]*INITIAL
    ba, bg = e[:, 9:12].copy(), e[:, 12:].copy()
    f = Filter(p[0], v[0], R[0], e)
    Hcam = E[[0, 1, 2, 6, 7, 8]]
    Vcam = np.diag(np.repeat([CAM_P**2, CAM_R**2], 3))
    nis_sum, count, rejected, flagged_bad = np.zeros((4, n))
    peak_mm, angle_deg, nees = np.zeros((3, n))
    traces = [[] for _ in cases]
    for k in range(1, STEPS):
        t = k-START
        z = noise[k, seed]
        f.predict(force[k-1]+ba+ACC*z[:, :3], w[k-1]+bg+GYR*z[:, 3:6])
        ba += BAW*np.sqrt(DT)*z[:, 6:9]
        bg += BGW*np.sqrt(DT)*z[:, 9:12]
        blind = (t >= 0) & (t < lengths)
        if k % 2 == 0:
            i = np.flatnonzero(~blind)
            if i.size:
                y = np.hstack((p[k]+CAM_P*z[i, 12:15]-f.p[i],
                               log(T(f.R[i]) @ R[k] @ exp(CAM_R*z[i, 15:18]))))
                f.correct(i, Hcam, y, Vcam)
        if k % 10 == 0:
            i = np.flatnonzero(blind & (modes != "imu"))
            if i.size:
                bad = np.isin(modes[i], ["biased", "gated", "robust"])
                V = np.where(modes[i] == "mismatch", RANGE/3, RANGE)[:, None, None]**2
                for a, anchor in enumerate(ANCHORS):
                    dist = np.linalg.norm(p[k]+R[k] @ TAG-anchor)
                    y = dist + RANGE*z[i, 18+a] + .45*bad*(a in (0, 4))
                    u = f.p[i]+f.R[i] @ TAG-anchor
                    length = np.linalg.norm(u, axis=1)
                    H = np.zeros((i.size, 1, 15))
                    H[:, 0, :3] = u/length[:, None]
                    H[:, :, 6:9] = -H[:, :, :3] @ f.R[i] @ hat(TAG)
                    nis, reject = f.correct(i, H, (y-length)[:, None], V,
                                            modes[i] == "gated", modes[i] == "robust")
                    nis_sum[i] += nis
                    count[i] += 1
                    rejected[i] += reject
                    if a in (0, 4):
                        flagged_bad[i] += reject & bad

        mm = 1000*np.linalg.norm(f.p + f.R @ TIP - (p[k]+R[k] @ TIP), axis=1)
        ang = log(T(f.R) @ R[k])
        deg = np.rad2deg(np.linalg.norm(ang, axis=1))
        peak_mm[blind] = np.maximum(peak_mm[blind], mm[blind])
        angle_deg[blind] = np.maximum(angle_deg[blind], deg[blind])
        i = np.flatnonzero(t == lengths-1)
        if i.size:
            err = np.hstack((p[k]-f.p[i], v[k]-f.v[i], ang[i], ba[i]-f.ba[i], bg[i]-f.bg[i]))
            L = np.linalg.cholesky(f.P[i])
            nees[i] = np.sum(np.linalg.solve(L, err[..., None])**2, axis=(1, 2))
        if t >= -20:
            for j, (duration, _) in enumerate(cases):
                if t > duration+30 or (t % 2 and t not in (duration-1, duration)):
                    continue
                a = j*SEEDS
                J = E[:3].copy()
                J[:, 6:9] = -f.R[a] @ hat(TIP)
                rms = 1000*np.sqrt(np.trace(J @ f.P[a] @ J.T))
                traces[j].append([10*t, round(mm[a], 3), round(deg[a], 5), round(rms, 3)])
    assert np.all(nees > 0) and np.isfinite(peak_mm).all()
    assert np.all(count == np.where(modes=="imu", 0, 9*((lengths+9)//10)))
    fields = []
    for j, (duration, mode) in enumerate(cases):
        s = slice(j*SEEDS, (j+1)*SEEDS)
        peak = peak_mm[s]
        fields.append(dict(
            duration_ms=duration*10, mode=mode,
            median_peak_mm=np.median(peak), p95_peak_mm=np.sort(peak)[int(np.ceil(.95*SEEDS))-1],
            worst_mm=peak.max(), pass_count=int((peak <= 20).sum()),
            median_angle_deg=np.median(angle_deg[s]), mean_nees=nees[s].mean(),
            mean_nis=nis_sum[s].sum()/count[s].sum() if count[s].sum() else None,
            rejected_pct=100*rejected[s].sum()/count[s].sum() if count[s].sum() else None,
            biased_rejected_pct=100*flagged_bad[s].sum()/(count[s].sum()*2/9)
                if mode=="gated" else None,
            clear_rejected_pct=100*(rejected[s]-flagged_bad[s]).sum()/(count[s].sum()*7/9)
                if mode=="gated" else None,
            peak_mm_by_seed=peak.round(4).tolist(), trace=traces[j]))
    paired = []
    draws = np.random.default_rng(42).integers(0, SEEDS, (20000, SEEDS))
    for duration in DURATIONS:
        peaks = {key[1]: peak_mm[i*SEEDS:(i+1)*SEEDS]
                 for i,key in enumerate(cases) if key[0]==duration}
        for mode, reference in [("clean","imu"), ("biased","imu"), ("gated","biased"),
                               ("gated","imu"), ("mismatch","clean"), ("robust","gated"), ("robust","biased")]:
            delta = peaks[mode]-peaks[reference]
            bounds = np.percentile(np.median(delta[draws], axis=1), [2.5, 97.5])
            paired.append(dict(duration_ms=duration*10, mode=mode, reference=reference,
                               median_delta_mm=np.median(delta), ci95_mm=bounds.tolist(),
                               improved=int((delta<0).sum())))
    return dict(seeds=SEEDS, start_ms=START*10, step_ms=int(DT*1000), paired=paired,
                nees95=(chi2.ppf([.025,.975], 15*SEEDS)/SEEDS).tolist(), cases=fields)


if __name__ == "__main__":
    check_jacobians()
    result = experiment()
    print("Mean NEES acceptance interval (ideal Gaussian model)",result["nees95"])
    for row in result["cases"]:
        print(row["duration_ms"],row["mode"],*(round(float(row[k]), 3) if row[k] is not None else "-"
              for k in ("median_peak_mm", "p95_peak_mm", "worst_mm", "pass_count",
                        "median_angle_deg", "mean_nees", "mean_nis", "rejected_pct")))
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, allow_nan=False, separators=(",",":"))+"\n")
