*Calibration   /   Sensor axes and radio offsets*

# Reserve an independent motion

For an axis sensor, use $y=Mx+b+\epsilon$. The diagonal of $M$ is gain. Off-diagonal terms mix axes. Fit the intercept and all nine matrix entries from a known excitation, then evaluate $M^{-1}(y-b)$ on an independently generated motion.

The synthetic accelerometer sees six directions of gravity. The rate sensor sees six known signed rotations at 2 rad/s. Each setting has 150 samples. Positive and negative means provide a second check independent of the stacked least-squares fit. The three-axis motion in [[Pivot fit]] supplies the 1,001 held-out samples.

| Vector RMS | Raw | Remove bias | Full affine |
|---|---:|---:|---:|
| Specific force, m/s² | .12709 | .06915 | .03396 |
| Gyroscope, rad/s | .02487 | .02428 | .00262 |

This model assumes linear time-invariant response and observable reference axes. Its gyro check extrapolates beyond the 2 rad/s setting. Real hardware would need additional rates, repeated thermal cycles and a check for saturation. The numerical parameters belong to this calibration trial. They are separate from the [[IMU]] filter noise model.

## When a better range does not mean a better survey

Start with nine nominal sites. Perturb each coordinate by a Gaussian draw with 18 mm standard deviation and assign a fixed offset to each range. Survey 300 known tag positions with 0.5 mm axis noise. Use the first 180 to fit $a_i,b_i$ from $z_{ij}\approx\|x_j-a_i\|+b_i$. Keep the last 120 clear-path positions out of the fit.

The extension uses 30 mm range noise. Corrupt 189 training ranges by +250 mm. Fit each site separately using ordinary least squares or a smooth robust loss of scale 45 mm. The clean-fit row uses an uncorrupted control copy of the same ranges.

| Fit | Test RMS | Median site error | Median offset error |
|---|---:|---:|---:|
| Nominal | 53.86 | 33.90 | 40.00 |
| Offset only | 45.01 | 33.90 | 28.04 |
| Clean least squares | 30.49 | 20.92 | 18.01 |
| Contaminated least squares | 43.43 | 54.02 | 31.25 |
| Robust, contaminated | 32.05 | 38.36 | 20.76 |

*All entries in mm. Test RMS pools 1,080 clear-path distances. Other columns evaluate hidden parameters in simulation.*

The robust model predicts held-out ranges better than the nominal model while its median site error increases. A site can move along the predominant view direction and trade that change against an additive offset. For a physical design, use an independent anchor survey and sample varied directions. [[UWB]] explains how the same distance enters navigation.

[Training design](../lab/results/calibration/design.json) · [Axis observations](../lab/results/calibration/axes.npz) · [Radio data](../lab/results/calibration/radio.npz) · [Anchor fits](../lab/results/calibration/radio-anchors.csv) · [Results](../lab/results/calibration/radio-summary.csv) · [Notebook](../lab/notebooks/08-Calibration.ipynb) · [[19 Calibration audit]]

[[Eight image points]] shifts every fitted camera together by 30 mm. Across 601 frames, local uncertainty and pixel residuals still pass. Retain check points outside the fitted coordinate chain in [[Field protocol]].

A fitted gain matrix does not locate a tool in the room. [[Check points]] tests a shared rigid transform on independent coordinates.
