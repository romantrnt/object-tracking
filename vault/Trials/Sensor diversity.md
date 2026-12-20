*Object Tracking   /   Architecture test*   ·   [[29 Matched budgets]]

# Give the simpler design the same budget

If two devices send independent poses, how much of the apparent gain comes from the number of corrections? If they fail together, how much independence remains?

## Equal precision, equal count

Use the motion of [[Delayed fusion]] with 64 new synthetic draws. The 100 Hz IMU and initial prior are shared. Each observed pose has 4 mm and 0.18° independent component deviations. Remove transmission delay in this test to isolate the observation schedule. Insert simultaneous observations jointly, with the appropriate lower triangular factor for the full measurement covariance. From 1.50 through 3.49 s, report median per-draw peak error in mm.

| Schedule | Poses | Tip | Wall | Passes | Mean NEES |
|---|---:|---:|---:|---:|---:|
| Single 25 Hz | 50 | 5.53 | 11.12 | 64 | 14.72 |
| Single 50 Hz | 100 | 4.12 | 9.30 | 64 | 13.92 |
| Independent pair, 25 Hz each | 100 | 4.09 | 9.30 | 64 | 13.93 |
| Correlation 0.90 ignored | 100 | 5.67 | 11.90 | 64 | 19.07 |
| Same correlation modelled | 100 | 5.38 | 11.06 | 64 | 14.47 |
| Both shifted 30 mm | 100 | 40.00 | 41.19 | 0 | 1187.94 |
| Both missing for 1 s | 50 | 18.19 | 17.56 | 37 | 13.83 |
| Separate 1 s outages | 50 | 5.50 | 10.53 | 64 | 14.27 |
| No poses | 0 | 55.97 | 41.94 | 2 | 14.63 |

For two equally noisy scalar components with correlation $\rho$ the average has variance $\sigma^2(1+\rho)/2$. At 0.90 this is $0.95\sigma^2$. Ignoring that correlation would assign $0.5\sigma^2$. In this case NIS divided by measurement dimension averages **0.999** even while the endpoint state NEES is high. [[Square root ESKF]] describes the two statistics. Use independent draws for endpoint consistency. The correlated time series cannot be counted as independent evidence.

![[diversity.svg]]

*Fig. A1 · Each left trace uses 50 delivered poses over 200 ticks. Grey marks the shared pause in the joint-loss arm. Right, an independent static point experiment. Fractions use all 6,144 requests. The 2 + 2 label means two bearings and two ranges.*

Two independent receivers alone offer no resolved peak advantage over an equal-rate reference on this path. Staggering their outages changes the paired median peak by −13.11 mm [−15.60, −11.80]. The [single 25 Hz comparison](../lab/results/diversity/pose-contrasts.csv) also shows why an uninterrupted simpler path could be enough.

## Compare actual observation operators

A bearing contributes two transverse scalar constraints and a range contributes one radial constraint. Keep the nominal scalar count at six, except for the two-bearing control. The [fixed layouts](../lab/results/diversity/scalar-design.json) use N1/N3 for two bearings, add N2 for three, use N6/N8 for two complementary ranges or N1/N2/N3/N4/N6/N8 for six ranges. The observed point is co-located across operators. The experiment assumes 1 mrad and 60 mm per scalar. Information is the sum of the two matrices in [[Room and rays]] scaled by reciprocal variances.

| Screen condition | Scalars received, mean | Missing | P95 among fits, mm | Within 20 mm |
|---|---:|---:|---:|---:|
| Two bearings | 3.10 | 2,752 | 39.85 | 2,809 |
| Three bearings | 4.56 | 768 | 18.25 | 5,199 |
| Two bearings and two ranges | 5.10 | 72 | 188.22 | 3,290 |
| Six ranges | 6.00 | 106 | 249.50 | 79 |

Here six describes scheduled scalar constraints. Occlusion changes the number received. The camera count, installed cost and information per scalar differ. Each solve starts 50 mm RMS per axis from the true point, with no regularization towards that guess. Full local rank does not exclude a second position. Of 18,960 viable volume cells the hybrid has no rank deficiencies, yet its P99 RMS bound is **491 mm**. Three bearings lose rank in 2,480 cells and give 16.69 mm P99 among the rest.

Under clear sight, equal counts give P95 of 16.11 mm with three bearings, 31.00 mm with the hybrid and 249.50 mm with six ranges. Assuming 6 mm range deviation instead brings the hybrid to 19.92 mm. This is sensitivity to an assumed tenfold improvement. A simulated +180 mm delay-equivalent error on screen-crossing radio paths drives the hybrid to 444.15 mm P95. It is a fault injection. No fabric transmission has been measured.

The first fit uses 14 depth-weighted line and range iterations. The [independent solver](../lab/src/solution_check.py) minimizes angular cross products and range residuals in a trust region on the previously unresolved full-rank cases. [Recovery table](../lab/results/diversity/recovered.csv). A single tag has additional limitations for attitude, as shown in [[UWB]].

[Pose design](../lab/results/diversity/pose-design.json) · [Results](../lab/results/diversity/pose-summary.csv) · [Per draw](../lab/results/diversity/pose-trials.csv) · [Point inputs](../lab/results/diversity/scalar-input.npz) · [Fits](../lab/results/diversity/scalar-fit.npz) · [Volume](../lab/results/diversity/scalar-volume.csv) · [Point table](../lab/results/diversity/scalar-trials.csv) · [Paired control](../lab/results/diversity/scalar-paired.csv) · [Notebook 16](../lab/notebooks/16-Diversity.ipynb)

[[Dependent estimates]] holds the marginal error fixed while varying shared information across reports.

[[When to publish a pose]] reassigns the exact same 50 error vectors to compare simultaneous and complementary losses. It scores every requested slot and separates actual update count from the optical age gate.

An added [[Moving reference]] can improve availability only if its room registration survives the object’s visibility gap. This creates a distinct control for a second sightline.
