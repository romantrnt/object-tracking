# How much does a range help while the cameras are blind?

A small radio residual can be a useful constraint. A persistent positive bias can pull the estimate towards a false trajectory. This controlled numerical study tests both effects with the same motion and sensor noise. It also checks whether the filter's uncertainty matches its errors.

[Source](inertial.py) · [Results and seed-level peaks](inertial.json) · [Independent physical validation protocol](fieldwork.md)

## Reading the result

Each seed gives one maximum Euclidean tip error over the blind interval. The table shows medians of those maxima in millimetres. Each row uses the same 32 independent noise streams. Every 250 ms run stays within 20 mm. Even the clean ranges meet that threshold in only one of 32 long gaps.

| Input during the gap | 250 ms | 2 s | Worst of 32 at 2 s | Passes at 2 s | Mean final NEES at 2 s |
|---|---:|---:|---:|---:|---:|
| IMU alone | 4.43 | 59.27 | 129.16 | 1 | 16.12 |
| IMU and clean ranges | 4.57 | 35.16 | 61.23 | 1 | 15.75 |
| Two biased ranges per epoch | 6.02 | 314.02 | 358.25 | 0 | 560.18 |
| Same biases, hard gate | 4.56 | 39.48 | 64.48 | 0 | 16.38 |
| Clean ranges, optimistic variance | 5.85 | 48.62 | 77.57 | 0 | 42.31 |
| Same biases, Cauchy weights | 4.41 | 58.06 | 122.39 | 0 | 25.25 |

**Does a clean range stream improve the same trial?** Subtract the IMU-only peak from the peak with ranges separately for each seed. At 250 ms the median difference is −0.018 mm with a 95% bootstrap interval of [−0.210, +0.066] mm. At 2 s it is −21.30 mm [−36.03, −13.58], and 28 of 32 seeds improve. A paired median can differ from subtracting two medians.

**Does the gate help at an identical input rate?** At 2 s the gate reduces the peak in all 32 matched trials compared with accepting every biased range. The median difference is −275.86 mm [−282.77, −265.60]. It discards all 1,280 deliberately corrupted ranges and 10 of 4,480 clean ones. A strong, constant 450 mm bias makes this an easy rejection problem. Weak biases, long correlated bursts and common errors across anchors can evade this test. The gate has no knowledge of the true corruption labels.

**What if every range must be retained?** Cauchy weighting retains all observations and improves on unweighted biased fusion for every long-gap seed. Persistent residuals retain some influence. The 2 s median peak increases by 22.13 mm [19.75, 30.64] relative to the hard gate. Different biases or tuning could reverse this ordering.

## What changes between experiments

This Python experiment has its own dynamics and clock. The [Rust timing demonstrator](../src/lib.rs) uses delayed pose and XYZ fixes with fixed gains to expose arrival order and replay. Comparing the absolute peaks between the two experiments would confound estimator, noise model, trajectory and timing. Only comparisons within a fixed experiment isolate a change.

Here the IMU runs at 100 Hz. Optical observations supply a complete body pose at 50 Hz outside the loss. Starting at 1.500 s the optical stream stops for 250 or 2,000 ms. During this interval only, the radio modes receive nine ranges every 100 ms, including one set at the instant of loss. No range is used before the gap, so every mode starts each paired comparison with the same prior. All measurements are synchronous with zero transport delay. The first optical updates return at 1.760 and 3.500 s, respectively.

The centre follows a smooth prescribed path within a 10 × 10 × 3 m volume. The IMU is at that centre. Rotation changes about all three axes. The tip is 180 mm along local +Y and the antenna is 80 mm along −Y. Nine anchors use the coordinates in [the room model](../src/room.rs). Each body orientation maps local coordinates into the room. One local lever arm therefore rotates the tip and another changes the measured ranges. A single radio tag cannot directly observe rotation about its own position.

## Error-state filter

The nominal state consists of world position and velocity, a rotation matrix in SO(3), and three-axis accelerometer and gyro biases. The 15-dimensional error state uses a local right perturbation, so the true rotation equals the nominal rotation multiplied by the exponential of the angular error. Time advances in 10 ms increments. With measured specific force and gyro rate, the nominal update is

$$
a_k = R_k(f_m-b_a)+g,\qquad
p_{k+1}=p_k+v_k h+\tfrac12 a_k h^2,\qquad
v_{k+1}=v_k+a_k h,\qquad
R_{k+1}=R_k\exp([\omega_m-b_g]_\times h).
$$

Gravity is −9.80665 m/s² along Z. The simulated sensor receives body-frame specific force and rotation increments from the discrete truth, plus biases and independent Gaussian noise. Truth and filter share the same integration convention. This removes integration mismatch from the experiment and can make simulation optimistic.

| Quantity | Assumed standard deviation per axis or scalar |
|---|---:|
| Initial centre, velocity, local rotation | 8 mm, 35 mm/s, 0.018 rad |
| Initial accelerometer and gyro bias | 0.055 m/s², 0.004 rad/s |
| Accelerometer and gyro noise per sample | 0.060 m/s², 0.006 rad/s |
| Bias random walk per square root second | 0.004 m/s², 0.0005 rad/s |
| Optical centre and orientation | 4 mm, 0.18° |
| Radio range | 60 mm |

These are explicit hypotheses. They are independent of device specifications. The covariance update is $P^- = F P F^T + Q$. Position and velocity share the same accelerometer error, giving a position–velocity cross block in Q. The force Jacobian couples tilt to acceleration. Bias variance grows with elapsed time. The discrete rotation step uses the right Jacobian. Optical corrections use a six-dimensional residual in position and the rotation logarithm.

Each range is updated individually, in N1 to N9 order. Given antenna offset $r$, anchor $a_i$ and unit vector $u$ from anchor to predicted antenna, the predicted observation and its Jacobian are

$$
\rho_i=\|p+Rr-a_i\|,\qquad H_i=(u^T,0,-u^T R[r]_\times,0,0).
$$

Each accepted correction uses the Joseph covariance update and an error reset with the right Jacobian. The tip Jacobian is $J=(I,0,-R[r_{tip}]_\times,0,0)$. The plotted prediction is $1000\sqrt{\mathrm{tr}(JPJ^T)}$ in millimetres. It estimates the root mean square distance under a locally unbiased model. A single excursion above that curve is possible even with correctly specified noise.

## Six treatments and two consistency checks

- **imu** propagates the full inertial state through the gap.
- **clean** fuses raw ranges with a 60 mm standard deviation.
- **biased** adds 450 mm to N1 and N5 during the gap. This models one possible non-line-of-sight effect without simulating radio propagation.
- **gated** uses the same biased samples. The scalar innovation is $y$, its variance $S=HPH^T+V$. Reject the observation when $y^2/S>9$.
- **mismatch** uses clean samples generated at 60 mm but assumes 20 mm. This overstates the precision by a factor of nine in inverse variance.
- **robust** uses the biased samples and a single Cauchy reweighting step with $w=1/(1+y^2/(4S))$. Replace $V$ by $V/w$ before computing the gain and Joseph update. Recompute the innovation variance for the update. A large residual retains a small weight. Treat the resulting covariance as an approximation because the weight depends on the observation.

**NIS** is the scalar squared normalized range innovation $y^2/S$ before gating or reweighting. Its mean is near one for matched clean measurements. The gated mean includes every attempted range, so it remains large even when bad observations are successfully rejected. No NIS is reported without ranges.

**NEES** is $e^T P^{-1}e$ for the complete 15-dimensional state error at the last blind sample, computed by Cholesky factorization. Each seed contributes once. Under ideal independent, zero-mean Gaussian errors with correct covariance, the mean over 32 seeds has a 95% reference interval of approximately [13.16, 16.96]. The matched long-gap filter gives 15.75 and the optimistic radio model gives 42.31. The second value warns of overconfidence. A mean inside the interval cannot establish full distributional consistency, especially for gated or reweighted updates.

## Reproduction and limits

From the repository root, run `OPENBLAS_NUM_THREADS=1 python3 docs/inertial.py`. The script checks finite differences of both offsets, range derivatives, the propagated covariance and exact noiseless dynamics. The root noise seed is 271828. Independent child generators supply the 32 trials. Bootstrap intervals use percentiles of 20,000 resampled medians of paired seed differences, with generator seed 42. Each interval describes one contrast without a multiple-comparison adjustment.

In [the data](inertial.json), each trace row contains time in milliseconds relative to loss, tip error in millimetres, full SO(3) angle error in degrees and predicted RMS tip error in millimetres. The trace shows the first seed every 20 ms plus boundary samples. Statistics use the entire 10 ms grid in the half-open blind interval. The angular summary is the median of per-trial maximum rotation errors. P95 uses nearest rank. A pass requires every sampled tip error within 20 mm in that interval.

The bootstrap covers generated noise and initial uncertainty for this trajectory and timing. It cannot establish performance in another room, at an arbitrary grip, during a new movement, or under clock drift. The model omits camera triangulation, shared clock errors, anchor survey uncertainty, intermittent packets and depth-camera interference. It offers no physical accuracy guarantee and makes no claim that nine anchors are optimal.

### Method references

- [Joan Solà, Quaternion kinematics for the error-state Kalman filter](https://arxiv.org/abs/1711.02508) develops local rotational errors, propagation, correction and reset.
- [Kalman Filter Auto-tuning through Enforcing Chi-Squared Normalized Error Distributions with Bayesian Optimization](https://arxiv.org/abs/2306.07225) discusses the limits of mean-only consistency checks.
