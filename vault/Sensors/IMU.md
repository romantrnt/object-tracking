*Inertial sensing   /   100 Hz state   ·   1 kHz fixture*

# What an accelerometer feels

At rest with the body upright, an ideal centre accelerometer reads **+9.80665 m/s²** along body Z. Its specific force excludes the common acceleration of gravity. A motionless gyro reads zero. In the navigation experiment $R$ maps vectors from body to room, so

$$
f_m=R^T(a-g)+b_a+n_a,\qquad
\omega_m=\omega+b_g+n_g.
$$

The synthetic IMU supplies per-sample deviations 0.060 m/s² and 0.006 rad/s. Bias increments have deviations $0.004\sqrt h$ m/s² and $0.0005\sqrt h$ rad/s with $h$ in seconds. Keep the per-sample parameters tied to the 10 ms interval. Reusing them unchanged at 1 kHz changes the implied continuous-time process.

## Two quick checks

A residual bias of 0.010 m/s² in one horizontal axis produces $\tfrac12bt^2=20$ mm after 2 s if integrated without correction. An initial tilt of 0.1° projects about 0.0171 m/s² of gravity into a horizontal axis, or roughly 34 mm in the same interval. Both calculations start at zero position and velocity error. They describe sensitivity, separate from the sampled results.

![[mechanical-lever.svg]]

*Fig. I1 · MuJoCo hinge, 1 ms samples. A 220 g cylinder rotates at its tip. Two ideal accelerometers on the same body disagree. The X position of the tip is fixed as the wall spot sweeps 2.37 m.*

For a rigid arm $r$ pointing from one sensor to another, the body-frame difference is $\dot\omega\times r+\omega\times(\omega\times r)$. The pivot fixture provides this check without estimating an unknown trajectory. See [[11 Fixtures]] and the [raw table](../lab/results/mujoco/pivot.csv).

## What feeds the estimator?

The Rust timing experiment uses exact increments plus a deterministic error term. The [[Square root ESKF]] instead integrates body-frame samples with estimated biases. The independent physical integration in [06-Mechanics](../lab/notebooks/06-Mechanics.ipynb) records ideal sensor outputs. Treat each as a separate test of the [[Frames and units]] contract.

[IMU generator](../lab/src/synthetic.py) · [Calibration parameters](../lab/results/raw/chain_schema.json) · [Source assumptions](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.md)

[[Sensor calibration]] tests the axis matrix on the three-axis motion from [[Pivot fit]].

[[20 Rail replay]] uses measured simulation forces to test four ways of reducing 1 kHz samples to 100 Hz.

The tilted pulse in [[WASM bench]] is an independent boundary test for the specific-force convention.
