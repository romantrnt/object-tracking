//! Rotation and timing diagnostics shared by the browser and the batch experiment.
use super::pose;

fn rotation(y: f64, p: f64, r: f64) -> [f64; 4] {
    std::array::from_fn(|i| pose(
        9+i, 0., 0., 0., y.to_degrees(), p.to_degrees(), r.to_degrees(), 0.,
    ))
}

/// Geodesic distance in degrees, invariant under either quaternion sign.
#[no_mangle]
pub extern "C" fn rotation_error(y: f64, p: f64, r: f64, a: f64, b: f64, c: f64) -> f64 {
    let q = rotation(y,p,r);
    let t = rotation(a,b,c);
    let dot: f64 = q.iter().zip(t).map(|(x,w)| x*w).sum();
    2. * dot.abs().min(1.).acos().to_degrees()
}

/// A planar sensitivity experiment. Inputs in m, degrees, seconds, and their rates.
/// During the clock error dt, the centre moves along X and the axis yaws.
/// Tip initially points along +Y. The wall is at Y = wall from the centre.
#[no_mangle]
pub extern "C" fn sensitivity(k: usize, arm: f64, wall: f64, speed: f64,
                              omega: f64, bias: f64, dt: f64) -> f64 {
    let a = (bias + omega * dt).to_radians();
    match k {
        0 => 1000. * (speed*dt + arm*a.sin()).hypot(arm*(a.cos()-1.)),
        1 if a.cos() > 1e-8 && wall > arm*a.cos() => 1000. * (speed*dt + wall*a.tan()).abs(),
        2 => 1000. * speed * dt,
        3 => a.to_degrees(),
        _ => f64::NAN,
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn quaternion_wrap_and_roll() {
        let d = rotation_error(0.,0.,0.,0.,0.,std::f64::consts::TAU);
        assert!(d<1e-6);
        assert!((rotation_error(0.,0.,0.,0.,0.,0.5).to_radians()-0.5).abs()<1e-8);
    }
    #[test]
    fn sensitivity_limits() {
        assert_eq!(sensitivity(0,0.18,5.,2.,0.,0.,0.005),10.);
        assert!((sensitivity(1,0.18,5.,0.,0.,1.,0.)-87.275).abs()<0.01);
        assert!(sensitivity(1,0.18,5.,0.,0.,90.,0.).is_nan());
    }
}
