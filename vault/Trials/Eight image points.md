*Optical geometry  /  matched observation count   ·   [[38 Common labels]]*

# Spend the second exposure on a new view

Hold the budget at eight measured image points, or sixteen scalar coordinates. Compare two independent samples from the same camera at one instant with two cameras observing four points each. Each sample has 0.18 px Gaussian noise per coordinate. Both draws share the same lens and survey errors. Instant repetition is deliberately favourable to the repeated view.

![[pixel-depth.svg]]

*Every row contains 601 rail frames under the screen mask. The asterisk marks five points in the two-view grip test. The vertical limit applies to the tip. N3, N4 and N7 are zero-based cameras 2, 3 and 6 in [the table](../lab/results/pnp/leverage-summary.csv). Shifting all cameras moves the fitted trajectory while preserving the projections.*

## Hold the estimator fixed

At every epoch, start at $(5,5,1.5)$ m with identity rotation and no motion prior. Minimize the sum of squared distorted pixel errors by damped Gauss–Newton in world translation and right-local rotation. [Independent SciPy fits](../lab/results/pnp/leverage-check.csv) use global rotation vectors and per-camera OpenCV calls on every thirtieth frame. The largest tip difference is under 0.002 mm. All four-view grip estimates use the same eight points per update in aggregate. The particular visible labels depend on the viewpoint.

| Views | Tip P95 (mm) | Tip peak (mm) | Wall P95 (mm) | Wall ≤50 mm |
|---|---:|---:|---:|---:|
| N3 twice | 411.27 | 698.82 | 562.92 | 79 |
| N4 twice | 225.50 | 317.29 | 429.96 | 108 |
| N3 + N7 | 3.83 | 5.75 | 49.08 | 575 |
| N3 + N4 | 2.24 | 3.26 | 41.95 | 592 |
| N3 + N4, grip | 2.59 | 3.86 | 46.97 | 579 |

For a tip lever $r$, $B=[I,-R[r]_\times]$. Local covariance is $B( J^T J )^{-1}B^T\sigma_{px}^2$ with camera parameters held fixed. Requiring three times its largest directional standard deviation below 20 mm and reprojection RMS below 0.55 px rejects all repeated corner views. It accepts all 601 N3 + N4 results even after a common +30 mm shift makes every tip fail. With $\pi(C_i(X-a_i))$, adding the same offset to $X$ and each $a_i$ cancels. [[Sensor calibration]] needs an external datum.

## Hold even the labels fixed

On just **103 of 601** instants behind the screen, N3 and N9 share four labels. The other 498 lack this particular overlap. Under identical label selection, repeating N3 gives 402.06 mm tip P95 and repeating N9 gives 7.81 mm. The joint fit gives 1.75 mm. This uses a separate initialization scheme. [Results](../lab/results/pnp/paired-summary.csv) · [Notebook](../lab/notebooks/24-Depth.ipynb).

Across the 2,264 eligible **open** pair-times, score 19 correspondence hypotheses by triangulation followed by a rigid fit. The unmodified mapping and six swaps in either view or both admit all clean, single and shared swaps with correct identity. Require under 0.8 px RMS and less than 60% of the next score. With different swaps in the two views every result is withheld. This restricted repair assumes one specific fault class. [Outcomes](../lab/results/pnp/repair-summary.csv) · [[Identity loss]] · [[Sensor diversity]].
