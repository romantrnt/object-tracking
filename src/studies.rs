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

/// One-axis motion from a tilted IMU. A horizontal pulse followed by braking.
/// The pitch angle is positive when body +X points upward in the XZ plane.
/// Time t in seconds, angles in degrees, bias in m/s² on the body X axis.
#[no_mangle]
pub extern "C" fn strapdown(
    k: usize, t: f64, pitch: f64, tilt_error: f64, bias: f64, pulse: f64, v0: f64,
) -> f64 {
    let t = t.clamp(0., 2.);
    let g = 9.80665;
    let (s, c) = pitch.to_radians().sin_cos();
    let (se, ce) = tilt_error.to_radians().sin_cos();
    let (sh, ch) = (pitch + tilt_error).to_radians().sin_cos();
    let a = if t < 0.5 { pulse } else if t < 1.5 { 0. } else if t < 2. { -pulse } else { 0. };
    let u = (t - 0.5).max(0.);
    let v = (t - 1.5).max(0.);
    let dv = pulse * (t-u-v);
    let dx = pulse * (t*t-u*u-v*v)/2.;
    let fx = a*c + g*s + bias;
    let fz = -a*s + g*c;
    let leak = -g*se + bias*ch;
    match k {
        0 => fx, 1 => fz, 2 => fx*ch-fz*sh, 3 => fx*sh+fz*ch-g,
        4 => v0+dv*ce+leak*t, 5 => v0*t+dx*ce+leak*t*t/2.,
        6 => a, 7 => v0+dv, 8 => v0*t+dx, 9 => leak,
        _ => f64::NAN,
    }
}

#[cfg(test)]
mod inertial_tests {
    use super::*;
    #[test]
    fn rotating_the_reference_removes_gravity() {
        for n in -90..=90 {
            for t in [0., 0.49, 0.5, 1.4, 1.5, 1.99, 2.] {
                let sample = |k| strapdown(k,t,n as f64,0.,0.,2.,0.3);
                for j in 0..3 {
                    assert!((sample([2,4,5][j])-sample(6+j)).abs() < 1e-12);
                }
                assert!(sample(3).abs()<1e-12);
            }
        }
    }
    #[test]
    fn coasting_braking_and_drift() {
        assert_eq!(strapdown(5,2.,0.,0.,0.,2.,0.),1.5);
        assert_eq!(strapdown(4,2.,0.,0.,0.,2.,0.),0.);
        assert_eq!(strapdown(5,2.,0.,0.,0.,0.,1.),2.);
        assert!((strapdown(5,0.5,0.,1.,0.,0.,0.)+0.0213944).abs()<1e-6);
    }
}
