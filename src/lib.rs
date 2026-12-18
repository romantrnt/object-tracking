//! A deterministic teaching model. All positions in metres, angles in radians.
//! The model uses a 2 ms step. It is intentionally simpler than an ESKF.
mod room;
mod studies;
type V = [f64; 6]; // tip xyz and yaw, pitch, roll, relative to +Y
const DT: f64 = 0.002;
fn truth(t: f64) -> V {
    let x = 5. + 1.6 * (0.76 * t).sin();
    let y = 4.6 + 1.05 * (0.96 * t).cos();
    let z = 1.43 + 0.33 * (1.9 * t).sin();
    let dx = 5. + 2.65 * (1.4 * t).sin() - x;
    let dz = 1.48 + 0.91 * (2.8 * t).sin() - z;
    [
        x,
        y,
        z,
        dx.atan2(10. - y),
        dz.atan2(dx.hypot(10. - y)),
        0.8 * (1.63 * t).sin(),
    ]
}
fn hit(p: V) -> [f64; 2] {
    [
        p[0] + (10. - p[1]) * p[3].tan(),
        p[2] + (10. - p[1]) * p[4].tan() / p[3].cos(),
    ]
}
#[derive(Clone, Copy, Default)]
struct Frame {
    p: V,
    v: V,
    age: i32,
}
// One row per delivery tick. Keep diagnostics separate from the 20-value pose ABI.
// Columns: arriving inputs (bits 1/2/4/8), accepted UWB axes (1/2/4),
// optical age at the UWB timestamp in ms, and local position changes in mm.
// Replaying history does not count as another packet arrival.
thread_local! {
    static ARRIVALS: std::cell::RefCell<Vec<[f64; 6]>> = const { std::cell::RefCell::new(Vec::new()) };
}
/// Borrowed until the next lab()/simulate() on this thread. Copy before running another scenario.
#[no_mangle]
pub extern "C" fn arrivals() -> *const f64 {
    ARRIVALS.with(|x| x.borrow().as_ptr().cast())
}
fn sample(f: &mut Frame, i: i32, k: i32, p: V, noise_scale: f64) -> u8 {
    let mut accepted = 0;
    let (sigma, weight, rate) = match k {
        0 => (0.004, 0.68, 0.027),
        1 => (0.007, 0.39, 0.019),
        _ => (0.105, 0.055, 0.0),
    };
    for j in 0..if k == 2 { 3 } else { 6 } {
        let noise = sigma
            * noise_scale
            * (if j < 3 { 1. } else { 0.26 })
            * (i as f64 * 0.047 + j as f64 * 5.2 + k as f64 * 1.8).sin();
        let r = p[j] + noise - f.p[j];
        if k == 2 && (f.age < 12 || r.abs() > 0.4) {
            continue;
        }
        accepted |= 1 << j;
        f.p[j] += weight * r;
        if j < 3 {
            f.v[j] += rate * r / (if k == 0 { 0.008 } else { 0.010 });
        }
    }
    if k != 2 {
        f.age = 0;
    }
    accepted
}
// Each observation is inserted at capture time, without changing past output.
// A short replay from the earliest delayed observation recomputes the live state.
#[no_mangle]
pub extern "C" fn simulate(frozen: i32, scene: i32, lag: i32) -> *mut f64 {
    lab(
        frozen, lag, 0, 0, 0, 5., 3., 4., 2., 4000, 6000, 1., 1., 5., 5., 1.5, 0., 0., 0., scene, 0,
    )
}
#[no_mangle]
pub extern "C" fn lab(
    frozen: i32,
    lag: i32,
    mode: i32,
    off: i32,
    barrier: i32,
    bx: f64,
    by: f64,
    bw: f64,
    bh: f64,
    begin: i32,
    end: i32,
    drift: f64,
    noise: f64,
    x: f64,
    y: f64,
    z: f64,
    yaw: f64,
    pitch: f64,
    roll: f64,
    scene: i32,
    covered: i32,
) -> *mut f64 {
    lab_with_rate(
        frozen, lag, mode, off, barrier, bx, by, bw, bh, begin, end, drift, noise, x, y, z,
        yaw, pitch, roll, scene, covered, 20,
    )
}
/// Integration stays at 500 Hz. Each permitted radio cadence spans an integer number of steps.
/// covered bits mask the LED array, Tundra and UWB (the no-radio control run).
#[no_mangle]
pub extern "C" fn lab_with_rate(
    frozen: i32,
    lag: i32,
    mode: i32,
    off: i32,
    barrier: i32,
    bx: f64,
    by: f64,
    bw: f64,
    bh: f64,
    begin: i32,
    end: i32,
    drift: f64,
    noise: f64,
    x: f64,
    y: f64,
    z: f64,
    yaw: f64,
    pitch: f64,
    roll: f64,
    scene: i32,
    covered: i32,
    radio_hz: usize,
) -> *mut f64 {
    let radio_period = match radio_hz {
        5 | 10 | 20 | 25 | 50 | 100 => 500 / radio_hz,
        _ => 25,
    };
    let n = 6001;
    let mut frames = vec![Frame::default(); n];
    let mut log = vec![[0.; 6]; n];
    let mut received = vec![0; n];
    let mut data = Vec::<f64>::with_capacity(20 * n);
    let path: Vec<_> = (0..=n)
        .map(|i| room::path(i as f64 * DT, mode, [x, y, z, yaw, pitch, roll]))
        .collect();
    frames[0].p = path[0];
    for j in 0..3 {
        frames[0].v[j] = (path[1][j] - path[0][j]) / DT;
    }
    let scene_mask = match scene {
        1 => 1,
        2 => 3,
        3 => 7,
        _ => 0,
    };
    let blocked: Vec<_> = path
        .iter()
        .enumerate()
        .map(|(i, p)| {
            let views = room::visible(p[0], p[1], p[2], barrier, bx, by, bw, bh, off);
            let mut mask = if (begin..end).contains(&(i as i32 * 2)) {
                frozen | scene_mask
            } else {
                0
            };
            mask |= room::optical_loss(views, covered) | (covered & 4);
            if (511 & !off).count_ones() < 4 {
                mask |= 4
            }
            mask
        })
        .collect();
    let disabled = |i: usize| blocked[i];
    for i in 0..n {
        let mut start = i;
        let mut radio = None;
        if i > 0 && disabled(i) & 8 == 0 { log[i][0] = 8.; }
        for (k, (period, delay)) in [(4, 4), (5, 6), (radio_period, (lag.clamp(0, 200) / 2) as usize)]
            .iter()
            .copied()
            .enumerate()
        {
            if i >= delay {
                let s = i - delay;
                if s % period == 0 && disabled(s) & (1 << k) == 0 {
                    // Frame zero is the known initial state, never corrected.
                    if s > 0 {
                        log[i][0] += (1 << k) as f64;
                        if k == 2 { radio = Some(s); }
                    }
                    received[s] |= 1 << k;
                    start = start.min(s);
                }
            }
        }
        for s in start.max(1)..=i {
            let mut f = frames[s - 1];
            f.age += 1;
            if disabled(s) & 8 == 0 {
                // Synthetic IMU increments derived from motion, with constant world-frame errors.
                for j in 0..3 {
                    if s > 1 {
                        f.v[j] += (path[s][j] - 2. * path[s - 1][j] + path[s - 2][j]) / DT
                            + [0.21, -0.08, 0.11][j] * DT * drift;
                    }
                    f.p[j] += DT * f.v[j];
                    f.p[j + 3] += path[s][j + 3] - path[s - 1][j + 3]
                        + DT * [0.015, 0.007, -0.009][j] * drift;
                }
            } else {
                for j in 0..3 {
                    f.p[j] += DT * f.v[j];
                }
            }
            for k in 0..3 {
                if received[s] & (1 << k) != 0 {
                    let before = f;
                    let axes = sample(&mut f, s as i32, k, path[s], noise);
                    if k == 2 && radio == Some(s) {
                        log[i][1] = axes as f64;
                        log[i][2] = (2 * before.age) as f64;
                        for j in 0..3 {
                            log[i][3 + j] = (f.p[j] - before.p[j]) * 1000.;
                        }
                    }
                }
            }
            frames[s] = f;
        }
        let f = frames[i];
        let a = hit(path[i]);
        let b = hit(f.p);
        data.extend(path[i]);
        data.extend(f.p);
        data.extend(a);
        data.extend(b);
        let e = (0..3)
            .map(|j| (f.p[j] - path[i][j]).powi(2))
            .sum::<f64>()
            .sqrt();
        data.extend([
            e * 1000.,
            (a[0] - b[0]).hypot(a[1] - b[1]) * 1000.,
            (f.age * 2) as f64,
            disabled(i) as f64,
        ]);
    }
    ARRIVALS.with(|x| x.replace(log));
    let ptr = data.as_mut_ptr();
    std::mem::forget(data);
    ptr
}
#[no_mangle]
pub unsafe extern "C" fn release(p: *mut f64) {
    // Safety: caller owns one unmodified allocation returned by simulate.
    drop(Vec::from_raw_parts(p, 120020, 120020));
}
#[no_mangle]
pub extern "C" fn wall(distance: f64, angle: f64, incidence: f64) -> f64 {
    1000. * distance * ((incidence + angle).to_radians().tan() - incidence.to_radians().tan())
}
#[no_mangle]
pub extern "C" fn alpha(dt: f64, speed: f64, cutoff: f64, beta: f64) -> f64 {
    let k = std::f64::consts::TAU * dt * (cutoff + beta * speed.abs());
    k / (1. + k)
}
#[no_mangle]
pub extern "C" fn replay(now: f64, past: f64, measurement: f64, gain: f64) -> f64 {
    now + gain * (measurement - past)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn geometry() {
        assert!((wall(5., 1., 0.) - 87.275).abs() < 0.01);
        assert!(wall(5., 1., 60.) > 340.);
    }
    #[test]
    fn time() {
        assert_eq!(replay(40., 20., 23., 0.5), 41.5);
    }
    #[test]
    fn lag() {
        assert!(alpha(0.01, 100., 1., 0.1) > alpha(0.01, 0., 1., 0.1));
    }
    #[test]
    fn dropout() {
        unsafe {
            let ptr = simulate(0, 2, 42);
            let v = std::slice::from_raw_parts(ptr, 120020);
            assert!(v.iter().all(|x| x.is_finite()));
            assert!(v[2500 * 20 + 18] > 980.);
            assert!(v[3600 * 20 + 18] < 25.);
            assert!(v[3600 * 20 + 16] < 20.);
            release(ptr);
        }
    }
}

/// Constant angular velocity extrapolation for a sinusoidal test motion.
#[no_mangle]
pub extern "C" fn advance(t: f64, delay: f64, horizon: f64) -> f64 {
    let phase = 3.2 * (t - delay);
    phase.sin() + 3.2 * horizon * phase.cos()
}
#[test]
fn no_delay() {
    assert_eq!(advance(0.0, 0.0, 0.0), 0.0);
}

/// World coordinates: Z up. The body axis is local +Y. Angles in degrees.
/// Result slots: 0..3 tip, 3..6 direction, 6..9 surface point, 9..13 quaternion.
/// 13 is the forward distance. Invalid surface points are NaN.
#[no_mangle]
pub extern "C" fn pose(
    k: usize,
    x: f64,
    y: f64,
    z: f64,
    yaw: f64,
    pitch: f64,
    roll: f64,
    arm: f64,
) -> f64 {
    let (a, b, c) = (-yaw.to_radians(), pitch.to_radians(), roll.to_radians());
    let dir = [-a.sin() * b.cos(), a.cos() * b.cos(), b.sin()];
    let tip = [x + arm * dir[0], y + arm * dir[1], z + arm * dir[2]];
    let t = if dir[1] > 1e-8 {
        (10. - tip[1]) / dir[1]
    } else {
        -1.
    };
    let (u, v) = (tip[0] + t * dir[0], tip[2] + t * dir[2]);
    let valid = t > 0. && (0.0..=10.).contains(&u) && (0.0..=3.).contains(&v);
    let ((sa, ca), (sb, cb), (sc, cc)) =
        ((a / 2.).sin_cos(), (b / 2.).sin_cos(), (c / 2.).sin_cos());
    let q = [
        ca * sb * cc - sa * cb * sc,
        ca * cb * sc + sa * sb * cc,
        sa * cb * cc + ca * sb * sc,
        ca * cb * cc - sa * sb * sc,
    ];
    match k {
        0..=2 => tip[k],
        3..=5 => dir[k - 3],
        6..=8 if valid => [u, 10., v][k - 6],
        9..=12 => q[k - 9],
        13 if valid => t,
        _ => f64::NAN,
    }
}
#[test]
fn one_tip() {
    let f = |k, yaw, roll| pose(k, 5., 5., 1.5, yaw, 0., roll, 0.18);
    assert_eq!(f(1, 0., 0.), 5.18);
    assert!((f(6, 30., 90.) - f(6, 30., 0.)).abs() < 1e-8);
    assert!(f(6, 180., 0.).is_nan());
    assert!(f(6, 70., 0.).is_nan());
    let norm = (9..13).map(|i| f(i, 35., 66.).powi(2)).sum::<f64>();
    assert!((norm - 1.).abs() < 1e-8);
}

#[test]
fn arrival_times_and_gate() {
    let p = simulate(3, 0, 48);
    ARRIVALS.with(|x| {
        let log = x.borrow();
        assert_eq!(log[0][0], 0.);
        for (bit, count) in [(1, 1249), (2, 998), (4, 239), (8, 6000)] {
            assert_eq!(log.iter().filter(|row| row[0] as i32 & bit != 0).count(), count);
        }
        let accepted = log.iter().position(|row| row[1] > 0.).unwrap();
        assert_eq!(accepted * 2, 4098);
        assert_eq!(log[2049][1..3], [7., 58.]);
        assert_eq!(log[2024][1..3], [0., 8.]);
        assert_eq!(log[3004][0] as i32 & 3, 1);
        assert_eq!(log[3006][0] as i32 & 3, 2);
    });
    unsafe { release(p) };
}
#[test]
fn radio_corrects_only_consistent_axes() {
    let mut f = Frame { age: 12, ..Default::default() };
    let bits = sample(&mut f, 50, 2, [0.41, -0.4, 0.1, 1., 1., 1.], 0.);
    assert_eq!(bits, 6);
    assert_eq!(f.p[0], 0.);
    assert_eq!(f.p[3..], [0.; 3]);
    assert_eq!(f.age, 12);
    assert_eq!(f.v, [0.; 6]);
}
