*Secondary analysis   /   External measurements   ·   [[Sources]]*

# A quiet tip can return far away

In a public stationary test, two positions reported after covering and uncovering the tracker were **195.221 mm apart**. If the physical point stayed fixed in one frame, at least one return missed it by **97.611 mm** or more. We can establish this result without knowing the point's absolute coordinates.

![[return-spread.svg]]

*Fig. E1 · Left, 23 August 2026. The same 60-frame holds give different numbers for successive differences and spread. Each bar averages 120 holds. Right, 20 July 2026. Signed projections use the line through returns 1 and 8, centred at the midpoint. The shaded band is illustrative. No reference was recorded before the first cover. Data by K. Rijnieks, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), independently transformed and plotted here.*

## A bound that survives a missing reference

For any fixed reference $u$, the triangle inequality gives

$$
\max_i\|x_i-u\|\geq\tfrac12\max_{i,j}\|x_i-x_j\|.
$$

The midpoint of returns 1 and 8 encloses all ten at this radius, so the bound is tight for this sample. The mean distance to the centroid is 55.138 mm, and the largest is 99.644 mm. Those two summaries answer a different question. Even after deleting whichever single return helps most, the half-diameter is at least **88.922 mm**. No more than three returns can share a 20 mm ball because every pair within it must be at most 40 mm apart. A pairwise test alone does not prove three fit.

The [source protocol](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/blob/162d9f7506554e409e2cabe0b2321be80f4fa084/analysis/occlusion.R) describes roughly four seconds covered and a sample roughly four seconds after uncovering. The table holds ten readings. It cannot establish the first safe frame, before/after displacement, speed dependence, cause, or probability of failure. It does require checking the room frame on re-entry in [[Release rule]] and [[Field protocol]].

## Three checks on the later axis experiment

[Raw tracker matrices](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084/data) transform a lever $(d,-d,11.5)$ mm with $d=177.44/\sqrt{2}$ mm. The rotation is in the source axes. Using the unrelated laboratory lever from [[Frames and units]] would change the point being scored. Across 28,800 frames the largest reconstruction discrepancy is 1.493 µm or less, consistent with CSV rounding. This is arithmetic agreement.

| Setup | Difference jitter, mm | Within-hold spread, mm | Error slope, mm/m | Intervals within 1 mm |
|---|---:|---:|---:|---:|
| 1LH | 0.293 | 1.306 | +0.64 | 25 / 60 |
| 2LHD | 0.092 | 0.282 | +10.95 | 5 / 60 |
| 3LHC | 0.173 | 0.317 | −1.60 | 18 / 60 |
| 4LHC | 0.193 | 0.285 | +4.71 | 15 / 60 |

Each configuration has two sessions. D denotes diagonal placement, C opposing placement. Per setup there are 30 variable intervals and 30 fixed 150 mm segments, each between two 60-frame means. Distance is the norm between tips, referenced to commanded axis travel. All 240 interval discrepancies fall within 20 mm. **63/240** fall within 1 mm. This cancels a rigid, common world offset. It cannot establish absolute accuracy or the scale at ten metres.

![[station-scale.svg]]

*Fig. E2 · Left, empirical distribution of the centred lag-one dot product normalized by the two adjacent sequence norms, 120 holds per setup. Right, straight lines fitted to the five mean length errors at 150, 300, 450, 600 and 750 mm. The 4LHC slope changes sign between sessions. Station count, layout, order and session are confounded.*

The frame-difference statistic is $J^2=\sum_k\mathrm{Var}(x_{i+1,k}-x_{i,k})/2$. With stationary scalar noise of variance $\sigma^2$ and lag correlation $\rho$, that term is $\sigma^2(1-\rho)$. Positive correlation suppresses the statistic. The median observed adjacent correlation is 0.765 across 480 holds, or 0.445 after removing a line per axis and hold. Drift, mechanical disturbance and the tracking pipeline can all contribute. The logging clock measures browser pose-event intervals, with P50/P95/P99 of 30.6/32.8/36.0 ms. It cannot time an optical sweep.

## Evidence boundary

The hardware archive README describes a 1.5–2 mm/m scale error with multiple stations. The later v2.1.0 data give slopes of +10.95, −1.60 and +4.71 mm/m with two, three and four stations. Preserve both with their dates. The archive alone cannot associate the earlier sentence with the later sessions. Do not average the slopes into a specification.

K. Rijnieks, [Lighthouse Stylus tracking characterization dataset](https://doi.org/10.5281/zenodo.23338806), v2.1.0. The data and results use CC BY 4.0. The authors describe *Lighthouse Stylus: A Low-Cost, Open Hardware, Spatial Input Device* by Rijnieks, Yoshida and Akmal as in preparation. This reanalysis changes calculations and figures and preserves the archive. See [[30 Stationary data]] and [18-Returns](../lab/notebooks/18-Returns.ipynb).

[Checks](../lab/results/stylus/checks.json) · [All 45 unique pairs in a symmetric matrix](../lab/results/stylus/separation.csv) · [Returns](../lab/results/stylus/recoveries.csv) · [Holds](../lab/results/stylus/captures.csv) · [Intervals](../lab/results/stylus/intervals.csv) · [Scale](../lab/results/stylus/comparison.csv) · [Provenance](../lab/results/stylus/provenance.json)

[[Runtime pose]] follows the controller call and its event fields. [[Dependent estimates]] tests the consequence of a mistaken independence assumption.

**Update.** [[Paired returns]] now checks actual enclosing spheres for all subset sizes. Returns 2, 5 and 10 fit together at 9.071 mm. The best four require 28.303 mm. This confirms the pairwise upper bound of three for this sample.
