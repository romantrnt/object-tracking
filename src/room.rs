//! Line-of-sight sandbox. A ray targets a single point, not a marker constellation.
use super::{truth, V};
pub fn path(t: f64, mode: i32, p: V) -> V {
    let mut a = truth(t);
    match mode {
        1 => {
            a[0] = 5. + 4.65 * (0.63 * t).sin();
            a[1] = 5. + 4.6 * (0.81 * t).cos();
            a[2] = 1.42 + 1.16 * (1.31 * t).cos();
        }
        2 => {
            a[0] = 5. + 2.15 * (1.9 * t).sin().tanh();
            a[1] = 5. + 1.4 * (0.89 * t).cos();
            a[2] = 1.3 + 0.36 * (6.4 * t).sin();
        }
        3 => return p,
        _ => return a,
    }
    let dx = 5. + 3.6 * (t * 1.3).sin() - a[0];
    a[3] = dx.atan2(10. - a[1]);
    a[4] = (1.55 + 1.1 * (t * 2.).cos() - a[2]).atan2(dx.hypot(10. - a[1]));
    a
}
pub fn node(j: usize) -> [f64; 3] {
    if j == 8 {
        return [5., 5., 2.9];
    }
    let z = if j < 4 { 2.75 } else { 0.65 };
    let (x, y) = [(0.6, 0.6), (9.4, 0.6), (9.4, 9.4), (0.6, 9.4)][j % 4];
    [x, y, z]
}
/// Distance fraction to the first obstruction when travelling from a mount.

#[no_mangle]
pub extern "C" fn cut(
    j: usize,
    x: f64,
    y: f64,
    z: f64,
    barrier: i32,
    bx: f64,
    by: f64,
    bw: f64,
    bh: f64,
) -> f64 {
    segment(node(j), [x, y, z], barrier, bx, by, bw, bh)
}
/// The LED path reaches the opposite face of an opaque obstacle.
#[no_mangle]
pub extern "C" fn from_led(
    j: usize,
    x: f64,
    y: f64,
    z: f64,
    barrier: i32,
    bx: f64,
    by: f64,
    bw: f64,
    bh: f64,
) -> f64 {
    segment([x, y, z], node(j), barrier, bx, by, bw, bh)
}
fn segment(a: [f64; 3], end: [f64; 3], barrier: i32, bx: f64, by: f64, bw: f64, bh: f64) -> f64 {
    if barrier == 0 {
        return 1.;
    }

    let half = if barrier == 2 { 0.23 } else { 0.035 };
    let bounds = [
        (bx - bw / 2., bx + bw / 2.),
        (by - half, by + half),
        (0., bh),
    ];
    let mut lo: f64 = 0.;
    let mut hi: f64 = 1.;
    for k in 0..3 {
        let d = end[k] - a[k];
        let (l, h) = bounds[k];
        if d.abs() < 1e-9 {
            if a[k] < l || a[k] > h {
                return 1.;
            }
        } else {
            let t1 = (l - a[k]) / d;
            let t2 = (h - a[k]) / d;
            lo = lo.max(t1.min(t2));
            hi = hi.min(t1.max(t2));
            if lo > hi {
                return 1.;
            }
        }
    }
    lo
}
#[no_mangle]
pub extern "C" fn visible(
    x: f64,
    y: f64,
    z: f64,
    barrier: i32,
    bx: f64,
    by: f64,
    bw: f64,
    bh: f64,
    off: i32,
) -> i32 {
    let mut mask = 0;
    for j in 0..9 {
        if off & (1 << j) == 0 && cut(j, x, y, z, barrier, bx, by, bw, bh) >= 1. {
            mask |= 1 << j;
        }
    }
    mask
}
#[test]
fn obstacle() {
    assert_eq!(visible(5., 5., 1., 0, 5., 3., 10., 3., 0), 511);
    assert_eq!(visible(5., 5., 1., 1, 5., 3., 10., 3., 0).count_ones(), 5);
    assert_eq!(visible(5., 5., 1., 1, 5., 5., 10., 3., 0), 0);
    assert_eq!(visible(5., 5., 1., 1, 5., 3., 10., 0.1, 1).count_ones(), 8);
}

/// A masked sensor stops producing usable observations for the entire run.
/// Bits 0 and 1 represent LED constellation and Tundra shielding respectively.
pub fn optical_loss(views: i32, covered: i32) -> i32 {
    (covered & 3) | i32::from(views.count_ones() < 2) | (i32::from(views & 15 == 0) << 1)
}
#[test]
fn same_mount_has_two_paths() {
    assert_eq!(optical_loss(511, 0), 0);
    assert_eq!(optical_loss(511, 1), 1);
    assert_eq!(optical_loss(511, 2), 2);
    assert_eq!(optical_loss(511, 3), 3);
    assert_eq!(optical_loss(1, 0), 1);
    assert_eq!(optical_loss(0b110000, 0), 2);
    assert_eq!(optical_loss(0, 0), 3);
}
#[test]
fn screen_is_hit_on_opposite_faces() {
    let a = cut(0, 0.6, 5., 1., 1, 0.6, 3., 1., 3.);
    let b = from_led(0, 0.6, 5., 1., 1, 0.6, 3., 1., 3.);
    assert!((0.6 + 4.4 * a - 2.965).abs() < 1e-9);
    assert!((5. - 4.4 * b - 3.035).abs() < 1e-9);
    assert_eq!(from_led(0, 0.6, 1., 1., 1, 0.6, 3., 1., 3.), 1.);
}
