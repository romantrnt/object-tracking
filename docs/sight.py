"""Eight image observations of a moving rigid pattern. SI units except pixels, mm in outputs.
Run from the project root. No external data or graphics hardware is required.
"""
from pathlib import Path
import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation

DOC = Path(__file__).parent
TIP = np.array([0., .18, 0.])
CONFIG = json.loads((DOC / 'camera-model.json').read_text())
LAYOUTS = {
    'N3×2': (3, 3), 'N4×2': (4, 4), 'N7×2': (7, 7),
    'N3+N7': (3, 7), 'N4+N7': (4, 7), 'N3+N4': (3, 4),
    'N3+N4*': (3, 4), 'N3+N4+N7+N8*': (3, 4, 7, 8),
}
SIGMA_PX = .18


def norm(x):
    return np.linalg.norm(x, axis=-1)


def tr(x):
    return np.swapaxes(x, -1, -2)


def skew(x):
    return -np.cross(x[..., None, :], np.eye(3))


def motion():
    """Step response of a sliding carriage and independent vertical torsion spring, both from rest."""
    t = np.arange(601) / 100

    def step(inertia, stiffness, damping, equilibrium):
        a = damping / (2 * inertia)
        w = np.sqrt(stiffness / inertia - a*a)
        return equilibrium * (1 - np.exp(-a*t)*(np.cos(w*t) + a/w*np.sin(w*t)))

    x = 4.35 + step(.5, 2., .025, .65)
    yaw = step(.002398, .046, .00055, -.12)
    p = np.column_stack((x, 5 + 0*t, 1.5 + 0*t))
    r = Rotation.from_euler('z', yaw[:, None]).as_matrix()
    axial = np.array([9, 31, 56, 87, 18, 38, 67, 78])
    phi = np.deg2rad([20, 149, 276, 87, 217, 345, 61, 205])
    obj = np.column_stack((.021*np.cos(phi), -.18 + .0036*axial, .021*np.sin(phi)))
    return t, p, r, obj, (axial < 28) | (axial > 72)


def cameras(key, ids, shift=0.):
    s = CONFIG[key]
    return (np.array(s['K']), np.array(s['D']), np.array(s['world_to_camera'])[ids],
            np.array(s['centres_m'])[ids] + [shift, 0., 0.])


def project(p, r, obj, cams, derivative=False):
    """Brown–Conrady projection. The last columns differentiate a right rotation increment."""
    K, D, C, A = cams
    fx, fy = K[0, 0], K[1, 1]
    k1, k2, p1, p2, k3 = D
    xyz = p[:, None] + obj @ tr(r)
    v = np.einsum('ntji,jki->ntjk', xyz[:, :, None] - A, C)
    x, y, z = np.moveaxis(v, -1, 0)
    assert z.min() > 0
    x = x/z
    y = y/z
    s = x*x + y*y
    radial = 1 + s*(k1 + s*(k2 + s*k3))
    u = fx*(x*radial + 2*p1*x*y + p2*(s + 2*x*x)) + K[0, 2]
    v = fy*(y*radial + 2*p2*x*y + p1*(s + 2*y*y)) + K[1, 2]
    xy = np.stack([u, v], -1)
    if not derivative:
        return xy
    g = 2*(k1 + s*(2*k2 + 3*s*k3))
    cross = x*y*g + 2*(p1*x + p2*y)
    xx = radial + x*x*g + 2*p1*y + 6*p2*x
    yy = radial + y*y*g + 2*p2*x + 6*p1*y
    du = fx*np.stack([xx, cross, -xx*x - cross*y], -1)
    dv = fy*np.stack([cross, yy, -cross*x - yy*y], -1)
    J = (np.stack([du, dv], -2) / z[..., None, None]) @ C
    dtheta = -r[:, None] @ skew(obj)
    return xy, np.concatenate([J, J @ dtheta[:, :, None]], -1)


def observe(p, r, obj):
    lens = cameras('reference', np.arange(9))
    ideal = project(p, r, obj, lens)
    directed = (obj * [1, 0, 1] / .021) @ tr(r)
    v = lens[3] - (p[:, None] + obj @ tr(r))[:, :, None]
    visible = (v*directed[:, :, None]).sum(-1)/norm(v) > .05
    visible &= ((ideal > 1) & (ideal < [1919, 1199])).all(-1)
    # The compared views are at Y = 9.4 m. All segments stay north of the screen.
    assert (p[:, None] + obj @ tr(r))[..., 1].min() > 3.435
    rng = np.random.default_rng(CONFIG['seed'])
    rng.bit_generator.state = CONFIG['stream']
    first = ideal + rng.normal(0., SIGMA_PX, ideal.shape)
    second = ideal + np.random.default_rng(706352).normal(0., SIGMA_PX, ideal.shape)
    return first, second, visible


def solve(y, mask, obj, cams):
    """Each sample starts at the room centre, identity orientation and no tracking prior."""
    n = len(y)
    p = np.tile([5., 5., 1.5], (n, 1))
    r = np.tile(np.eye(3), (n, 1, 1))
    lm = np.full(n, .001)
    frozen = np.zeros(n, bool)
    for _ in range(45):
        pixel, J = project(p, r, obj, cams, True)
        J = (J*mask[..., None, None]).reshape(n, -1, 6)
        e = ((y-pixel)*mask[..., None]).reshape(n, -1, 1)
        a, b = tr(J)@J, tr(J)@e
        a_lm = a + lm[:, None, None]*np.eye(6)*(a + 1e-7)
        dx = np.linalg.solve(a_lm, b)[..., 0]
        scale = np.maximum(norm(dx[:, :3])/.45, norm(dx[:, 3:])/.35)
        dx /= np.maximum(scale, 1.)[:, None]
        pn = p+dx[:, :3]
        rn = r@Rotation.from_rotvec(dx[:, 3:]).as_matrix()
        after = project(pn, rn, obj, cams)
        future = (((y-after)*mask[..., None])**2).sum((1, 2, 3))
        improve = (future <= (e**2).sum((1, 2))+1e-12) & ~frozen
        p[improve] = pn[improve]
        r[improve] = rn[improve]
        frozen |= improve & (norm(dx) < 1e-7) & (lm < 1.)
        lm = np.where(improve, lm*.25, lm*5).clip(1e-10, 1000.)
        if frozen.all():
            break
    assert frozen.all(), "An unconverged solve needs explicit withholding"
    pixel, J = project(p, r, obj, cams, True)
    rms = np.sqrt((((y-pixel)*mask[..., None])**2).sum((1, 2, 3))/mask.sum((1, 2)))
    J = (J*mask[..., None, None]).reshape(n, -1, 6)
    P = np.linalg.inv(tr(J)@J)*SIGMA_PX**2
    B = np.concatenate([np.broadcast_to(np.eye(3), r.shape), -r@skew(TIP)], axis=-1)
    local_mm = 3000*np.sqrt(np.linalg.eigvalsh(B@P@tr(B))[:, -1])
    return p, r, rms, local_mm


def wall(tip, rot):
    axis = rot[..., 1]
    u = (10.-tip[:, 1])/axis[:, 1]
    q = tip + u[:, None]*axis
    assert (u > 0).all() and ((q[:, [0, 2]] >= 0) & (q[:, [0, 2]] <= [10, 3])).all()
    return q


def check_projection(p, r, obj, cams):
    """Twelve central differences check all six coordinates against the pixel derivative."""
    _, J = project(p, r, obj, cams, True)
    for k, h in enumerate(np.eye(6)*1e-6):
        def perturb(sign):
            return project(p+sign*h[:3], r@Rotation.from_rotvec(sign*h[3:]).as_matrix(), obj, cams)
        num = (perturb(1.)-perturb(-1.))/2e-6
        np.testing.assert_allclose(J[..., k], num, atol=2e-6, rtol=0)


def build():
    t, p, r, obj, grip = motion()
    tip = p+r@TIP
    hit = wall(tip, r)
    measured, repeat, visibility = observe(p, r, obj)
    check_projection(p[::60], r[::60], obj, cameras('survey', np.arange(9)))
    rows = []
    traces = []
    for label, nodes in LAYOUTS.items():
        ids = np.array(nodes)-1
        assert (cameras('reference', ids)[3][:, 1] == 9.4).all()
        mask = visibility[:, :, ids].copy()
        if label.endswith('*'):
            mask &= grip[None, :, None]
        n = mask.sum((1, 2))
        assert np.all(n == (5 if label == 'N3+N4*' else 8))
        y = measured[:, :, ids].copy()
        if ids[0] == ids[1]:
            y[:, :, 1] = repeat[:, :, ids[0]]
        variants = []
        for cal, key, offset in [('ideal', 'reference', 0.), ('fitted', 'survey', 0.), ('shift', 'survey', .03)]:
            pos, rot, rms, spread = solve(y, mask, obj, cameras(key, ids, offset))
            est = pos + rot@TIP
            delta = (est-tip)*1000
            d = norm(delta)
            wall_mm = norm(wall(est, rot)-hit)*1000
            keep = (rms < .55) & (spread <= 20)
            q = lambda x: float(np.percentile(x, 95))
            rows.append(dict(views=label, model=cal, n=int(n[0]), frames=len(d), rms95=q(rms),
                             tip95=q(d), peak=d.max(), wall95=q(wall_mm), bad=int(sum(d>20)),
                             wall50=int(sum(wall_mm <= 50)), spread95=q(spread),
                             kept=int(sum(keep)), kept_bad=int(sum(keep & (d > 20)))))
            # Store 10 Hz plot samples. All reported metrics use all 601 frames.
            variants.append(np.stack([d, wall_mm, rms, spread], axis=1)[::10].round(5).tolist())
            if key == 'survey' and not offset:
                ref_pixel, ref_tip = rms, est
            if offset:
                np.testing.assert_allclose(rms, ref_pixel, atol=1e-6)
                np.testing.assert_allclose(est, ref_tip + [.03, 0., 0.], atol=1e-5)
        traces.append(variants)
    with (DOC/'sight.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: (round(float(v), 5) if isinstance(v, (float, np.floating)) else v)
                        for k, v in row.items()})
    for row in rows:
        if row['views'] == 'N3+N4':
            print(row)
            assert row['kept'] == 601 and row['bad'] == (601 if row['model']=='shift' else 0)
    data = dict(rows=list(csv.DictReader((DOC/'sight.csv').read_text().splitlines())),
                traces=traces, step_s=.1)
    (DOC/'sight.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False)+'\n')


if __name__ == '__main__':
    build()
