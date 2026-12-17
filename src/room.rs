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
/// Return first intersection fraction or 1.0 if the segment is clear.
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
    if barrier == 0 {
        return 1.;
    }
    let a = node(j);
    let half = if barrier == 2 { 0.23 } else { 0.035 };
    let bounds = [
        (bx - bw / 2., bx + bw / 2.),
        (by - half, by + half),
        (0., bh),
    ];
    let mut lo: f64 = 0.;
    let mut hi: f64 = 1.;
    for k in 0..3 {
        let d = [x, y, z][k] - a[k];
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
