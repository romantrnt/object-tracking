*Calibration    /    Four reference points · 27 independent targets*    ·    [[Sensor calibration]]    ·    [[One signal for two tools]]

# Check points

Two independent optical systems can share the same bad room transform. Can four external points establish the missing frame? This experiment deliberately distinguishes the points used to solve the transform from those used to score it.

![[room-controls.svg]]

*Room X and Y span 10 m, Z spans 3 m. The contours describe predicted 3D RMS at mid-height. Each panel labels its own levels. The four squares are projected calibration controls. The nine crosses stand for one of three test layers. Synthetic coordinates.*

## Fit in one frame and score in another

Give both optical paths a common yaw error of 0.23° around the room centre and translate the centre by 30 mm in X. Keep the room-fixed radio anchors unchanged. Hold optical correspondence noise at 2 mm per coordinate on four noncoplanar controls. Place their centroid at $(1,1,1.1)$ m in a compact $0.4\times0.4\times0.3$ m box, then use a distributed $8\times8\times2.3$ m box around $(5,5,1.5)$ m. The same noise is used in each comparison. Location and spread change together. This measures the layouts as a pair.

Let $x_i$ denote a point in the optical frame and $y_i$ its surveyed room coordinate. Fit the proper rotation $Q$ to centered pairs with [SciPy's Kabsch solver](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.transform.Rotation.align_vectors.html). Recover $b=\bar y-Q\bar x$. Transform a tool position by $Qp+b$ and its orientation by $QR$. The residual on the controls and the displacement of an independent target answer different questions.

| Geometry | RMS on controls | RMS on test grid | Model prediction |
|---|---:|---:|---:|
| Compact | 2.448 mm | 41.90 mm | 42.31 mm |
| Distributed | 2.446 mm | 2.38 mm | 2.39 mm |

*4,096 independent fits, seed 40699. Exact targets at all combinations of X, Y = 0.3, 5, 9.7 m and Z = 0.3, 1.5, 2.7 m. The grid and the calibration coordinates are disjoint.* [Estimates](../lab/results/GR-001/expected.csv) · [solver comparison](../lab/experiments/paired/registration.py).

### Two routes to the uncertainty

For small random errors, form $A_i=[I\; -[y_i-\bar y]_\times]$, stack the controls and set $P=\sigma^2(A^\top A)^{-1}$. At any target $s$, the expected squared displacement is approximately $\operatorname{tr}(A_s P A_s^\top)$. No per-observation fit residual enters this prediction. A shared rigid frame also gives cross-covariance $A_s P A_t^\top$ between distinct tools. Treating that error as independent at every frame would predict a spurious reduction with time.

The independent expression in [Fitzpatrick, West and Maurer, Eq. 46](https://doi.org/10.1109/42.736021) uses the three principal axes of the control cloud. With $d_k$ the perpendicular distance of a test point to axis $k$ and $f_k$ the RMS perpendicular distance of the controls,

$$E\|\delta s\|^2 \approx \frac{3\sigma^2}{N}\left(1+\frac13\sum_{k=1}^3\frac{d_k^2}{f_k^2}\right).$$

For both layouts the expected mean squared residual at the controls is about $(1-2/N)3\sigma^2=6$ mm². The two target formulas agree within $10^{-10}$ relative tolerance at all 54 layout–target combinations. These expressions rely on small independent isotropic errors in one point set. A wrong survey is a systematic error outside that model.

## How much painting survives?

Now freeze one fitted transform per paired session. Supply it to both optical estimators without any extra covariance inflation. Simulate 64 sessions with both tools present, hold the first 20 ms of each eligible segment, then score at presentation. All five cases issue 60,160 answers in 102,272 present device requests.

| Optical frame | Test grid RMS, mm | Wrong outputs | Correct joint instants out of 26,496 issued |
|---|---:|---:|---:|
| Exact | 0 | 0 | 26,496 |
| Shift and yaw uncorrected | 37.08 | 60,150 | 0 |
| Compact fit | 39.06 | 33,797 | 9,571 |
| Distributed fit | 2.34 | 0 | 26,496 |
| Distributed, survey shifted 30 mm | 30.04 | 60,154 | 0 |

The distributed fit and the shifted survey have identical residuals to numerical precision. Both devices see the same translation. A physically independent check point in the true room frame would expose this failure. The uncorrected yaw and translation also illustrate why a wall-only check is insufficient. The maximum wall error stays at 45.75 mm while nearly every position fails. The beam can cancel part of a positional error.

Measure control uncertainty independently. Reserve test points near the corners, near the intended wall and at several heights. Test both tips and both beams after moving a node or changing the room map. [[Field protocol]] describes the wider acceptance test.

[Survey coordinates and fitted transforms](../lab/results/GH-001/correspondences.npz) · [per-target displacements](../lab/results/GH-001/checks.csv) · [per-draw errors](../lab/results/GH-001/detail.csv) · [summary](../lab/results/GR-001/summary.csv) · [[85 After the gap|Run journal]]

**External check.** [[87 An axis the distance cannot see]] recovers a real three-reference experiment from the authors’ v2 release. A sign error can be invisible in a distance-only check.

[[Three touches]] tests the same design question on a qualified physical artifact. [[Shaft clearance]] checks what the nominal holder can reach.
