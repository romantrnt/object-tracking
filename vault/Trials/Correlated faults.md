*Synthetic validation   /   256 draws, then 192 fresh draws   ·   [[35 Shared faults]]*

# The filter can reject the good side of the room

At a true centre $(5,5,1.5)$ m with identity rotation, give N1, N4, N5 and N8 the distances to a point **420 mm east** of the centre, retaining the −80 mm antenna lever. This adds between 296 and 304 mm to those four ranges. Keep the other five exact. With a centred prior a 3σ rule rejects all four bad ranges. Give it the displaced prior with the same 8 mm spatial deviation. It now retains **all four bad ranges** and rejects **four good ranges**. Its updated centre stays 419.7 mm east. This constructed test uses no random noise. It does not estimate the probability of that prior.

![[gate-choice.svg]]

*Fig. G1 · Left, standardized sequential residuals on exactly the same packet. A zero bar means the observation agrees with the prediction. Right, a separate stochastic study with 256 independent draws. Coverage is the fraction inside a nominal 15-dimensional 95% uncertainty ellipsoid at 3.49 s. “Labels” grants the actual fault labels as a diagnostic bound.*

## Change dependence while holding each range history fixed

Use [[Delayed fusion]] with fresh noise, 20 radio bursts at 100 ms spacing and 50 ms delay. Keep capture times and nine noise terms per burst identical across policies. In one case four western links share a two-state obstruction. At each burst an inactive state switches on with probability 0.18 and an active one persists with probability 0.78. Start in stationarity (0.45). Active ranges receive 70 mm plus common and independent exponential excesses with means 75 and 15 mm. This synthetic stress test was designed to reveal dependencies. It was not fitted to the radio archive in [[Radio quality]].

In a second case permute the complete 20-burst excess histories independently across draws at each affected anchor. Every anchor retains exactly the same multiset of histories, including persistence. This removes forced synchronization. Finite permutations leave residual correlation and couple the shuffled draws. Use that case descriptively.

## Separate evidence from decisions

Let $\nu$ be the nine residuals at capture, $S=HPH^T+\sigma^2 I$ and $g$ the four ones for one face of the cuboid, zero elsewhere. For each of six faces test the score

$$
T_g=\frac{g^TS^{-1}\nu}{\sqrt{g^TS^{-1}g}}.
$$

A maximum above 3.2 marks the corresponding face. Also remove individual prior residuals above 3σ in magnitude. Process retained ranges jointly. This candidate uses a directional hypothesis. For comparison use sequential 3σ in both orders, Cauchy weighting, and whole-burst rejection above the 99.73rd percentile of $\chi^2_9$. The label-assisted control discards exactly the perturbed links. It is infeasible online.

| In the joint fault | Median peak, mm | Peak P95, mm | Passed / 256 | Bad retained | Clean rejected | Mean NEES |
|---|---:|---:|---:|---:|---:|---:|
| Unfiltered joint update | 86.64 | 173.33 | 2 | 100% | 0% | 54.94 |
| Sequential 3σ | 57.29 | 114.91 | 3 | 68.91% | 0.32% | 28.63 |
| Reversed 3σ | 58.36 | 117.50 | 3 | 68.90% | 0.31% | 28.75 |
| Cauchy | 53.46 | 106.09 | 6 | 100%, weighted | 0% | 24.93 |
| Whole burst | 49.72 | 108.54 | 3 | 43.98% | 17.14% | 22.08 |
| Face | 38.48 | 77.99 | 4 | 23.43% | 0.87% | 17.39 |
| Known labels | 34.73 | 59.64 | 9 | 0% | 0% | 15.14 |

A median peak summarizes 200 samples per draw, then takes the median across draws. The face control improves 218 of 256 relative to 3σ. The median paired change is −16.35 mm (bootstrap interval −20.70 to −12.64). It still fails the maximum in 252 runs. With clear radio the plain joint update cuts the median from 55.86 to 33.45 mm and improves 214 runs relative to the IMU. Yet full-gap passes fall from 17 to 11. Preserving a small maximum is a distinct objective.

![[gate-transfer.svg]]

*Fig. G2 · Left, empirical distributions of peak tip error for synchronized and separately permuted histories. Right, new motion noise and fault draws. Negative values favour the face detector. Bars show pointwise percentile intervals for paired medians using 20,000 draw resamples, seed 42. No family-wide significance claim.*

## Can the detector transfer?

With another 192 draws the face rule helps on the south wall and when the affected face moves every 500 ms. Two links produce a paired interval spanning zero. On diagonally distributed anchors it drops 7.52% of the good observations. When **all nine** are corrupted it is worse than scalar gating by a median paired 9.30 mm. The burst rule does better there (39.89 mm median peak). An assumption about where faults can occur is part of the estimator. It deserves an explicit test.

## Whose covariance survived selection?

The first clear vector innovation has mean NIS 8.62 across 256 draws. For an ideal Gaussian prediction the 95% reference interval is 8.49–9.53 using $9\times256$ degrees of freedom divided by 256. Assess a single endpoint per independent draw for NEES. Its reference interval is 14.34–15.68. With correctly modelled clear radio the mean is 15.26. Assuming 20 mm noise when the true deviation is 60 mm raises it to 42.12 and reduces 95% coverage to 19.5%.

Under joint corruption the face rule's mean retained marginal statistic is 1.009. Its initial vector NIS is 21.40 and its 95% state coverage is 87.9%. A statistic after selection can look calibrated while the state is overconfident. Do not pool serial tests into extra degrees of freedom. Robust weighting, missed modes and linearization all affect calibration. [[Square root ESKF]] defines injection and tangent errors.

[Scenario](../lab/results/clusters/design.json) · [Raw ranges and permutations](../lab/results/clusters/inputs.npz) · [Exact packet](../lab/results/clusters/masking.csv) · [All policies](../lab/results/clusters/summary.csv) · [Per draw](../lab/results/clusters/draws.csv) · [Paired costs](../lab/results/clusters/vs-hard.csv) · [Other shapes](../lab/results/clusters/holdout.csv) · [Innovation records](../lab/results/clusters/bursts.csv)

[[Positive range mixture]] asks what happens when the affected group is itself uncertain. [22-Selection](../lab/notebooks/22-Selection.ipynb) checks both calculations.

[[Signed radio data]] checks the physical sign of an obstruction in the archive. The positive-delay model used here applies to one range. A difference also contains a subtracted path.
