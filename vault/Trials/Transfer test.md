*Trial M   /   From mechanics to optical processing and navigation*

# Does the result survive a new motion?

The source generates its trajectory on the same discrete grid as its propagation model. The [rail](../lab/results/mujoco/rail.xml) moves under spring and hinge dynamics integrated at 1 ms. It supplies independent body acceleration, angular rate, antenna position and LED geometry. [[Pixel reconstruction]] converts the synthetic pixels into poses. [[Square root ESKF]] sees only observations and a prior.

![[rail-study.svg]]

*Fig. M1 · Left, integration error with ideal sensors over six seconds. The ordinate is logarithmic. Right, 32 noisy draws with a two-second optical loss. The dashed rules mark the 20 mm tip limit on each axis. Five red points pass while coasting and fail with radio. One green point does the reverse.*

## Before adding random errors

A single accelerometer sample cannot represent the whole interval faithfully when its body rotates. Within each 10 ms block integrate relative orientation $Q_j$ from the gyro with $Q_0=I$. Rotate every specific force back into the initial frame of the interval, then use trapezoidal weights.

$$
\bar f=\frac{1}{10}\sum_{j=0}^{9}\frac{Q_j f_j+Q_{j+1}f_{j+1}}{2},\qquad
\bar\omega=\frac{\log Q_{10}}{0.01}.
$$

This uses the intervening **relative** gyro motion. No world orientation enters the reduction. Against the ideal MuJoCo trajectory it reduces six-second peak drift to 0.043 mm, compared with 81.59 mm from taking the first sample. This comparison isolates discretization, so it says little about bias drift in hardware.

## End-to-end assumptions

For the noisy test, apply the baseline 100 Hz sample noise after reduction. Reuse the initial errors and the additive sensor noise across policies. The camera part uses 32 fresh pixel draws with the fitted extrinsics and a static screen. The simulated [[Lighthouse]] poses and [[UWB]] ranges use the same conditional noise assumptions as [[Delayed fusion]]. Both optical streams are additionally removed during the scheduled gap.

| IR source and policy | Peak tip, mm | Passes | Mean NEES |
|---|---:|---:|---:|
| Generic pose, all visible | 3.97 | 32 | 15.66 |
| Pixel poses, generic weights | 3.05 | 32 | 210.91 |
| Pixel poses, axis weights | 0.74 | 32 | 32.55 |
| Axis weights, coast in gap | 38.10 | 7 | 17.92 |
| Axis weights, clean ranges | 29.68 | 3 | 18.53 |
| Axis weights, biased ranges | 302.61 | 0 | 473.15 |
| Axis weights, gate on bias | 33.29 | 3 | 19.11 |

*Median of the individual sampled maxima over 1.50–3.50 s. Position and angular scales come from the separate calibration segment in [[21 Pose covariance]]. NEES is a full-state consistency check. A nominal reference value of 15 assumes a calibrated Gaussian error model.*

The visible optical fit performs well for position but its covariance is overconfident. The gap changes the quality ranking. A binary continuity budget can select a different policy than a median objective. The rail is an easier, constrained motion than a freehand task, and the noise is simulated.

[Transfer implementation](../lab/src/transfer.py) · [Integration table](../lab/results/transfer/preintegration-summary.csv) · [Sensor data](../lab/results/transfer/rig-sensors.npz) · [Separate truth](../lab/results/transfer/rig-truth.npz) · [Twelve comparisons](../lab/results/transfer/summary.csv) · [Weight test](../lab/results/transfer/weights.csv) · [Notebook](../lab/notebooks/09-Transfer.ipynb) · [[20 Rail replay]]
