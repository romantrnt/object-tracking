# What can the extra sensors explain?

[Interactive experiments](https://romantrnt.github.io/object-tracking/?lang=en#study) · [Report pp. 37–48](../dist/Object-Tracking-EN.pdf#page=37) · [Rebuild](reproduce.sh) · [Physical protocol](fieldwork.md)

Three comparisons separate useful viewpoints, timing and measurement quality. Each uses synthetic truth. The rows use different units of replication and cannot be pooled into one accuracy claim.

| Question | Paired input | Vary | Score |
|---|---|---|---|
| Can four observations be more informative? | Same point, noisy prior and camera noise | Four upper views or four selected from nine | P95 of 3D point error per realization |
| What survives a gap? | Same motion, error waveform and clock | Channels lost and gap onset | Full-run peak, held time, error at restart |
| Can extra ranges hurt? | Same trajectory, inertial noise, range noise and initial uncertainty | Bias, rejection and assumed variance | Peak tip error within each gap, NEES and NIS |

## Hold the observation count fixed

The [geometry maps](survey.md) predict local sensitivity at known positions. The [triangulation calculation](rays.py) tests what happens when the selector only has an approximate position. Place 8 × 8 points at 1.25 m pitch, starting 0.625 m from each wall, on planes 0.65, 1.50 and 2.50 m high. Draw an independent prior error with standard deviation 50 mm per axis. At the prior, rank all 126 subsets by the trace of inverse bearing information and choose the smallest. No current camera value enters this choice.

For each true direction, project a standard Gaussian vector into its tangent plane, multiply by 0.001 and renormalize after addition. For a measured unit vector $u_i$, camera centre $a_i$ and prior distance $d_i$, minimize the weighted squared distances to the lines. With $A_i=(I-u_i u_i^T)/d_i^2$ the normal equations are

$$
\left(\sum_i A_i\right)\hat p=\sum_i A_i a_i .
$$

All arms use the same weights on shared cameras. Across 32 paired noise realizations, the selected four beat the upper four 32 times. The median change in per-run P95 is −4.16 mm, with a paired percentile bootstrap interval of [−4.42, −3.94] mm at 95%. Resample 32 entire pairs with replacement 20,000 times. The pooled percentiles 12.06 and 7.97 mm describe all 6,144 samples per arm. Percentiles use NumPy linear interpolation here. The interval describes noise variation for this grid. The nine-camera choice requires extra hardware and a prior. A fixed subset optimized on held-out routes could narrow the difference.

In [rays.json](rays.json), top, pick and all use four upper, four selected and nine cameras. The n9 and common rows perturb the recorded origins after fixing directions and weights. Adding the same translation $b$ to every origin adds $(\sum_i A_i)b$ to the right hand side. Thus the estimate moves by exactly $b$ and every line residual stays unchanged. A 30 mm shift of N9 alone produces 453 violations, compared with 6,144 for the common shift. External control points are essential to detect a shared error.

## Separate loss, latency and confirmation

[Run the Rust core](trials.mjs) · [Scoring](../web/trials.mjs) · [Packet replay](timing.md) · [Processed data](trials.json)

Sample the same trajectory every 2 ms from 0 to 12 s. Loss applies at capture in a half-open interval. A packet already in flight can arrive after loss begins. Camera and Lighthouse pose fixes and UWB position fixes enter at their original timestamps. The simulator replays later increments and received fixes. During the gap a radio fix can constrain translation without supplying roll. Output pauses when optical age exceeds 80 ms. The timer is independent of whether the simulation knows that the error is small.

* [subsets.csv](subsets.csv) uses all 16 masks for [4 s, 6 s). Add 1 to disable camera pose, 2 for Lighthouse, 4 for UWB and 8 for inertial increments. Tip and wall are maxima in mm including held frames. Angle is the maximum full rotation error in degrees using the absolute quaternion dot product. Shown is peak tip error while output is permitted. Held counts 2 ms per suppressed sample. Breach is the first time in ms above 20 mm, or −1.
* [paired.csv](paired.csv) compares masks 3 and 7 at 33 onsets from 1,000 to 8,872 ms, every 246 ms, for each of five durations. WithU and solo are peak tip errors in mm with and without radio. First is time from onset to the first breach with radio, blank if none. The 165 pairs share one deterministic path. Counting these starts as independent measurements would give misleading confidence intervals.
* [restart.csv](restart.csv) records the first six delivery epochs at or after the gap. Simultaneous optical packets count once. Sources uses bits 1 and 2 for received optical sources. Time is relative to the end of the gap in ms. At +16 ms in the reference run the tip misses by 11.58 mm, the projection by 26.28 mm. Recovery depends on which point matters.

With both optical paths absent for two seconds in the reference run, radio reduces the peak from 605.89 to 330.94 mm yet the first breach moves **earlier**, from 4,232 to 4,198 ms. Both outputs pause for 1,934 ms. This trade-off disappears if one reports only peak reduction. The original timing model gives bit-identical output with the upper four nodes and with all nine in open view across every mask. Its visibility thresholds cannot answer the geometry question.

## What follows from the inertial model?

The [ESKF study](inertial.md) uses local rotation errors on SO(3), inertial propagation, optical pose corrections and individual radio ranges on a common clock. Radio is coupled at range level. The timing simulation instead consumes already estimated positions. The two models isolate different effects and cannot establish the advantage of one estimator over another. Compare the [32 paired runs](inertial.json) within each condition. The 3σ rule tests consistency with a prediction. It does not identify a physical cause such as multipath. A common error can survive that rule.

One tag constrains its position. Rotation about that point can leave the measured ranges unchanged. An on-axis tip and hit can be insensitive to roll even while the body orientation is wrong. Asymmetric, identified features and a separate rotation metric matter for that reason. The [clock experiment](../src/studies.rs) perturbs time and axis alignment together. For the given 2 m/s and 180°/s, 5 ms plus 0.1° gives 13.14 mm at the tip and 97.28 mm on the plane. This is a geometric sensitivity, not a measured latency.

## The outstanding comparison

To test the entire architecture, record synchronized raw streams and an independent tip and wall reference. Compare the best simple layout chosen on training routes with a larger layout on unseen routes, then repeat after independent remounts. At fixed geometry compare modalities both at their native rates and with a matched observation budget. Match deadlines and compute. Include a same-modality extra-camera control. A pose, a scalar range and an inertial increment carry different information even when packet counts match.

Predeclare maximum tip error and longest invalid interval as separate criteria. Also score the first displayed hit after a gap, false rejections during real turns, and acquisition-to-light latency. Pair conditions within each independently repeated motion and calibration session. Report effect sizes and intervals over sessions, not over adjacent samples. Retain the worst individual run. No current experiment measures a physical maximum, a display latency distribution or an optimal number of nodes. No trained fusion model enters the comparison.
