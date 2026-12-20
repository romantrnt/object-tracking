*Physical data    /    120 files  ·  4,320 test placements*    ·    [[87 An axis the distance cannot see]]    ·    [[Check points]]

# Three touches set the frame

A technician uses the first three positions on a reference object to tell the system where every other position should be. Errors at those three touches travel together through the entire run. The same measurements support two defensible coordinate frames. How much does that choice matter?

![[fixture-frame.svg]]

*Each operator block contributes 20 files. The first three touches define the transform. The 36 other touches determine the score. Figure and reanalysis use F. Salerno, [AR tooltip tracking raw data and processing codes, v2](https://doi.org/10.17632/jxww2xj2dr.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

## Keep the measurement count fixed

The directed frame puts its origin exactly at $L_1$, defines $x$ by $L_2-L_1$ and uses the third point to fix the plane and the positive side of $y$. In each observer frame form this orthonormal basis, then subtract the two local measurements. This recovers the published method. The independent fit minimizes

$$
\sum_{i=1}^3 \|Rp_i + t - q_i\|^2, \qquad R^T R=I, \quad \det R=1.
$$

Here $p$ is measured and $q$ is scanner-qualified. Eliminate translation by centring both clouds. For an SVD $U\Sigma V^T$ of $\sum (p_i-\bar p)(q_i-\bar q)^T$, the column rotation is $R=V\,\mathrm{diag}(1,1,\det(VU^T))U^T$. Scale is fixed. The independent quaternion calculation agrees within $3.7\times 10^{-11}$ mm over all tested positions, including poorly conditioned sets. One frame can reduce the control residual by construction. The test error is free to increase.

| Same 36 tests per file | Directed RMS | Rigid RMS | Change, 95% interval | Runs improved |
|---|---:|---:|---:|---:|
| HoloLens 2 and planar marker | 3.350 | 2.874 | −0.476 [−0.684, −0.261] | 42 / 60 |
| SR305 pair and fluorescent spheres | 4.806 | 4.017 | −0.789 [−1.044, −0.541] | 44 / 60 |

All lengths are millimetres. P95 falls from 6.490 to 5.372 and 8.594 to 7.733. Intervals use 5,000 paired resamples of whole files within the same operator, rotation and distance level, seed 160907. Each cell contains only five files. These are conditional sensitivity intervals. The three operators cannot characterize the population. [Setup](../lab/results/TF-001/setup.json) · [paired estimates](../lab/results/TF-001/paired.csv) · [operator effects](../lab/results/TF-001/operators.csv) · [independent solver](../lab/results/TF-001/solver.csv).

## Which four seats?

Keep 2, 4, 6 and 8 within each nine-seat group exclusively for testing. Select four controls from the other 20. This gives 4,845 possible sets on exactly the same 16 test positions per file. No measured error enters the geometric ranking. Predicted RMS follows the small-error model in [[Check points]]. Treat the other 16 observations as **unused for fitting**. Their *locations* are part of the design. This is a known target region.

![[fixture-ranking.svg]]

*Two rankings of the same sets. The geometry score is a multiple of independent per-axis noise on the measured side. Residual and test RMS values are pooled in mm. Sets share data, so correlations describe this enumeration only.*

- **Weak axis.** Seats 1, 5, 9 and 18 are nearly aligned. The rotational information condition number is 425.2. Control residuals are low at 1.55 and 1.67 mm, yet tests reach RMS 14.24 and 11.07 mm. For the two setups respectively, 89 and 62 of 960 test positions exceed 20 mm.
- **Distributed.** Seats 9, 10, 27 and 32 give condition 2.54. Their residuals increase to 1.89 and 2.27 mm. Test RMS drops to 2.66 and 3.16 mm. None of the 960 measured placements per setup exceeds 20 mm. That observation applies to these files.
- **A useful counterexample.** The geometry winner ranks 1,778th and 431st by measured test RMS. Its simple isotropic noise model is useful for detecting bad shapes and insufficient to choose the empirical optimum. Minimizing the current fit after examining all 20 measured candidates costs extra observations. It yields 2.57 and 3.93 mm. These values cannot be credited to a four-touch acquisition.
- **A separate calibration campaign.** Choosing a four-seat set using the other two operators' test errors gives 2.36 and 3.06 mm on the excluded operator. Choosing by their control residuals instead gives 3.06 and 5.35 mm. The physical locations repeat. This is exploratory selection on the same fixture with three folds. It requires sacrificial calibration data and independent checks on a new fixture.

[All 9,690 rows](../lab/results/TG-001/sets.csv)  ·  [methods](../lab/results/TG-001/strategies.csv)  ·  [operator holdouts](../lab/results/TG-001/folds.csv)  ·  [fit against test by file](../lab/results/TG-001/decisions.csv)

**Decision.** Use a proper rigid fit for the room controls, record the distribution and residual at *separate* check locations, then repeat after remounting. A geometrically strong layout must also pass [[Shaft clearance]]. The test sees different procedures at a small fixture. It cannot rank bare sensors or establish tracking during motion, fabric loss or two simultaneous visits. [[Field protocol]] · [[88 Change one seat]].

[[94 Four controls on the bench]] checks the portable coordinates used to vary the registration points.
