[English](bounds.md) · [Русский](bounds.ru.md) · [简体中文](bounds.zh-CN.md)

# Which observations can we trust?

The object moves in a 10 × 10 × 3 m room. Estimate its room-frame origin, full attitude, a physical tip 180 mm along body +Y and a forward ray to the wall at room Y = 10 m. **Keep the 20 mm limit on the tip at every requested instant. In the added tests, check a separate 20 mm maximum for absolute room XYZ of the body origin.** A missing pose prevents a complete pass. The 95% time budget, 100 mm excursions and 50 mm wall criterion below are alternative diagnostics. Neither a small RMS nor a small P95 proves the maximum.

**Reproduction.** Follow the [build instructions](../README.md) and run `sh docs/reproduce.sh` from the project root. The individual steps below use [pinned Python packages](requirements.txt). Pages 60, 70–71 and 73–76 use open measurements. The other figures use models or interface examples. The standard build reads compact, attributed tables. The optional commands below regenerate the measured inputs from their public archives. No device connection or network traffic is needed for scoring.

```sh
python docs/boundaries.py
python docs/sight.py
python docs/returns.py
python docs/budgets.py
python docs/bridge.py
python docs/order.py
python docs/reentry.py
python docs/radio_checks.py
```

<a id="twins"></a>

## [57 · Two trajectories with identical observations](https://romantrnt.github.io/object-tracking/?lang=en#twins)

Let `s(t) = (4.5 + 0.5t, 5, 1.5)` m be the radio tag. Set `r = (0, −0.08, 0)` m in body axes. Rotate by ±ωt about vertical, set `p = s − Rr` and choose the opposite constant gyro bias in each case. The tag position is identical. Both gyroscopes report zero and both accelerometers measure `Rᵀ(p″ − g) = ω²r − g` because r is horizontal. The IMU origins have different initial velocities by 2ω‖r‖. Setting r to zero removes that difference.

At ω = 0.5°/s and t = 2 s the two wall hits differ by `10 tan(1°)` m. The triangle inequality forces a miss of at least 87.27 mm in one history for any single answer. This witness assumes unknown biases and no optical direction during the interval. It does not imply that every excited trajectory is ambiguous. [Equations and tests](boundaries.py) · [126 samples](opposite.csv) · [Solà on attitude conventions](https://arxiv.org/abs/1711.02508).

<a id="incidence"></a>

## [58 · From a tip to a finite surface](https://romantrnt.github.io/object-tracking/?lang=en#incidence)

The normal distance d is measured from the rotation centre. The tip and beam are coaxial. A yaw error of magnitude δ moves the tip by `360 sin(δ/2)` mm. With a fixed wall the hit moves by `d [tan(θ + δ) − tan θ]` along X. Compare that exact result with the local derivative at θ. Evaluate both rays on their own planes. A survey error moves the wall centre along Y or rotates the plane about its vertical centre line.

Withhold if `abs(n·u) < 10⁻⁸`, the parameter along the beam is negative, or the hit lies outside the 10 × 3 m rectangle. This numerical guard alone cannot protect against uncertain incidence. Propagate sensor and wall survey uncertainty before release. A depth or LiDAR scan can supply static geometry. It provides no through-fabric pose here. [Cases](incidence.csv) · [RoomAlive](https://www.microsoft.com/en-us/research/project/roomalive/).

**Axial roll.** Point the calibrated body axis at the wall along the normal. Let the tip sit 180 mm along the axis and e mm to one side. Let the beam tilt by β toward that side. The impact circle has signed radius `r = e + (1000d − 180) tan β` in mm for d in metres. Its chord for roll φ is `2 abs(r sin(φ/2))`. With e = 0 and β = 0.30°, a half turn at 5 m moves the hit by 50.48 mm while the tip stays fixed. The diameter compares two possible rolls. The best unconstrained centre estimate has worst-case distance abs(r). [730 exact checks](axial.csv).

[Salemi Parizi, Whitmire and Patel, AuraRing](https://doi.org/10.1145/3369831) measured a position and a direction relative to the wrist, with a single magnetic axis. Roll is unobserved. Sections 3 and 7 and Table 1 describe the geometry and evaluation at separations of 8.1–15.6 cm. The handwriting comparison in Fig. 19 uses optical wrist data. No accuracy or reach is transferred to the block on page 68. A free object also needs a verified direction sign.

<a id="centroids"></a>

## [59 · What eight image points buy](https://romantrnt.github.io/object-tracking/?lang=en#centroids)

A 0.50 kg carriage and a torsional spring follow analytical step responses for 6 s. For each of 601 poses, project known, uniquely labelled lights with the Brown–Conrady model into 1920 × 1200 images. Check emission angle and image bounds. Pixel noise has SD 0.18 px on each axis. A second sample from the same view is independent at the same time. The normal budget is eight 2D points. The grip mask leaves five for N3 + N4 and eight for four cameras.

[Fit](sight.py) translation and a right rotation increment from the same neutral start every frame. Check the projection Jacobian numerically. The RMS is per point. An illustrative check combines RMS below 0.55 px and a three-standard-deviation major semiaxis of tip uncertainty ≤20 mm, using the local inverse normal matrix. It omits extrinsic uncertainty. Add +30 mm in X to every surveyed camera. Every N3 + N4 frame passes both checks and every tip misses the target. A global shift cancels from the images. [24 comparisons](sight.csv).

[Camera model](camera-model.json) uses seed 440719 and preserves the generator state after 26 calibration views and a separate 3D survey. Reserve visible control points with indices divisible by four. Repeat exposures use 706352. Optional `python docs/camera_setup.py` checks the fit with OpenCV 5.1. Only `--write` replaces the calibration. [Survey code](camera_setup.py).

<a id="returns"></a>

## [60 · How far apart are stationary returns?](https://romantrnt.github.io/object-tracking/?lang=en#returns)

**Measured records, reanalysed.** Keep each instrument in its own coordinate system. Assume a single unknown fixed point within a record. For each k find the smallest ball covering at least k positions. Enumerate centres supported by one to four affinely independent points in their affine hull. For each centre take the kth nearest distance and minimize over centres. For the full set, half the farthest pair distance supplies a lower bound. Its midpoint attains that bound in both records.

**K. Rijnieks (2026)**, [Lighthouse Stylus, Tracking Characterization Dataset v2.1.0](https://doi.org/10.5281/zenodo.23338806). The [public snapshot](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084) supplies `occlusion_recovery_2026-07-20.csv`. Ten single readings about four seconds after uncovering. Trials 1 and 8 differ by 195.22 mm. At most 3/10 fit a 20 mm ball.

**D. C. Niehorster, L. Li and M. Lappe (2017)**, [ViveTestCodeData v1.0.0](https://doi.org/10.5281/zenodo.569884), [Fig. 8](https://doi.org/10.1177/2041669517708205), `cover_uncover_HMD3.mat`. Five seconds after recovery, average 180 frames per hold. Among 20 means, 16 fit a 20 mm ball. All need 54.66 mm. These bounds describe different protocols. They cannot identify first safe return time, absolute room accuracy or a product ranking.

Both source series and the [derived rows](returns.csv) and [bounds](returns.json) use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Positions were converted from metres to millimetres and centred independently after the reductions above. [Importer and solver](returns.py) verify member hashes. To rebuild from the two archives with `h5py` installed, run `python docs/returns.py --from-archives STYLUS.tar.gz VIVE.zip`.

<a id="runtime"></a>

## [61 · A pose query is timed at the requested instant](https://romantrnt.github.io/object-tracking/?lang=en#runtime)

Separate the physical sample time, packet receipt, filter decision, time requested by the renderer and first emitted light. Convert to one clock with a measured offset and rate. Store uncertainty, sequence ID, reference space and any origin reset. A requested time in the future implies prediction. Zero prediction horizon does not certify a fresh optical observation.

[OpenXR](https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/spaces.adoc#L657-L862) distinguishes valid from tracked separately for position and orientation. Discard invalid components. A last-known position may remain valid. An orientation may still be tracked by inertia. [OpenVR pose](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L357-L369) has an aggregate status and a [prediction argument](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L2514-L2531) on the absolute pose query. Optical age, covariance and sharing of IMU data remain unknown from those fields.

The [306 decisions](pose-policy.csv) illustrate six input types. Receipt is at 100 ms. At 110 ms the qualified sample at 95 ms passes an illustrative 30 ms limit, the one at 79 ms fails. An opaque pose can supply a preview. An independent update needs a unique, calibrated, time-aligned observation with checked uncertainty and dependence. Reset the stroke on a reference jump. Device behaviour during loss still requires a logged test.

<a id="dependence"></a>

## [62 · What if the reports share an error?](https://romantrnt.github.io/object-tracking/?lang=en#dependence)

Generate 8192 independent static trials with seed 206173. Each axis has standard deviation 8 mm. A fraction f of the variance comes from one common normal variable. The rest is independent in the prior and follows a stationary first-order process with coefficient ρ in successive reports. Let C denote the resulting correlation matrix. For weights w summing to one the exact per-axis variance is `64 wᵀCw` mm². The known-correlation solution uses weights proportional to `C⁻¹1`. Collapse identical copies to one observation.

With f = 0.6, ρ = 0.9 and 60 reports, the flat mean has SD 6.71 mm. Compare the empirical coverage of nominal 95% regions with a three-dimensional noncentral chi-square CDF. Equal-weight covariance intersection preserves one 8 mm marginal here. It protects against unknown dependence under the stated covariance assumptions. A 30 mm bias in the reports violates the centring assumption. [Rows](dependence.csv) · [Cros et al., Eq. 4](https://arxiv.org/abs/2403.03543).

<a id="masking"></a>

## [63 · Rejection depends on the prior](https://romantrnt.github.io/object-tracking/?lang=en#masking)

Keep the observed ranges fixed. Set the body at (5, 5, 1.5) m, with the radio tag 80 mm behind its origin. Replace the four western ranges by exact distances from a point 420 mm east. The other five remain exact. Process N1 to N9 once in sequence, using `H = [uᵀ, 0, −uᵀR[r]×, 0, 0]` where u points from anchor to tag. Accept if the absolute residual is within k standard deviations of the innovation, `S = HPHᵀ + σ²`. Use a 60 mm range SD and an 8 mm prior position SD.

At k = 3 a displaced, overconfident prior accepts all four biased readings, rejects four clean ones and ends 419.70 mm east. A correct start rejects the four biases. These deliberately coordinated errors expose masking and false rejection. A scalar threshold cannot certify the accepted set. [183 prior and gate pairs](boundaries.json) · [Update](inertial.py).

<a id="closure"></a>

## [64 · What a closed loop misses](https://romantrnt.github.io/object-tracking/?lang=en#closure)

Take eight corner paths with signed differences in the order `d(i+1) − d(i)`. For a false location with distances D add `b = D − d − min(D − d)` to the true distances d. All delays in metres are nonnegative. The differencing operator cancels the constant, so the measurements match the false location and sum to zero around the cycle. With a 300 mm X shift the longest extra path is about 420 mm. We check 101 shifts between −500 and +500 mm. This is a geometric construction with simultaneous observations.

In a moving experiment, preserve individual timestamps, anchor order and antenna offset. [Zhao et al., UTIL, Eqs. 1–4](https://arxiv.org/abs/2203.14471) and the [dataset](https://learnsyslab.github.io/util-uwb-dataset/) document a flying radio platform with optical reference. Its metal obstacle and flight paths do not supply a fabric propagation law. This figure uses the [constructed paths](boundaries.py) only.

<a id="budgets"></a>

## [65 · A fair comparison of two pose streams](https://romantrnt.github.io/object-tracking/?lang=en#budgets)

Use the [15-state filter](inertial.md) and [motion](chain.py). There are 64 independent disturbances at 100 Hz with seed 29643 and two arrays of synthetic pose errors with seed 29644. After 1.5 s of shared history, score 200 ticks without radio or packet lag. Each pose has independent axes with SD 4 mm and 0.18°. The two-stream covariance has off-diagonal blocks ρR. The motion is fixed and the estimator receives no truth during scoring.

In `same_loss` both 25 Hz streams are available only from 2.50 through 3.49 s. In `reassign` move exactly the same 25 B errors to 1.50–2.49 s. The script asserts equality of the complete lists of 50 error indices. The median peak falls from 18.19 to 5.37 mm. A continuous single 25 Hz stream gives 5.53 mm. Relabelling two colocated streams produces identical estimates. Physical diversity is valuable when it changes the joint loss or error process.

For 64 independent endpoint errors, a nominal Gaussian 95% interval for mean NEES is 13.69–16.37 with 15 coordinates per trial. Ignoring ρ = 0.90 yields 19.07 while the reported NIS per coordinate is near one. Modelling ρ yields 14.47. NIS divides by 6 or 12 according to the update. Successive innovations are not counted as independent trials. [Trial rows](budget-trials.csv) · [Code](budgets.py).

<a id="availability"></a>

## [66 · Coverage and accuracy have different denominators](https://romantrnt.github.io/object-tracking/?lang=en#availability)

For each of the 12800 requests, classify the result as withheld, issued within 20 mm or issued outside 20 mm. In the shared outage, 12216 tip positions and 12212 body positions meet the limit without suppression. Only 37 of 64 trials have complete tip success. With an 80 ms optical age limit, 6848 tips pass and 5952 are missing. Conditional accuracy is 100% and useful time is 53.5%. In each run the loss is 930 ms. Zero passes are complete.

[Table](budgets.csv) uses `age_ms=2500` as an inactive cut. `withheld_ms` is per run. Counts pool trials. The P95 and maximum use released estimates. Median peaks use the whole underlying trajectory so that gating never changes the estimator score. Discrete samples do not bound the continuous path. For physical validation log aligned time to first light, P50/P95/P99, maximum error, gaps and reacquisition. [Protocol](fieldwork.md).

<a id="relative"></a>

## [67 · Can a moving reference locate the wall?](https://romantrnt.github.io/object-tracking/?lang=en#relative)

W is the room, B a single optional wearable block and H the object. `T(W,B)` maps B coordinates to W. A local sensor can provide both displacement and rotation in `T(B,H) = inv(T(W,B)) T(W,H)`. A common rigid displacement applied to both world poses cancels exactly. The [test](bridge.py) translates both by 150 mm parallel to the wall. The relative measurements are unchanged while the hits move by 150 mm. A known block attitude restores a direction. A world or surface origin still needs independent registration.

[Whitmire, Salemi Parizi and Patel, Aura](https://doi.org/10.1145/3307334.3326090) report 5.5 mm filtered and 0.8° median at arm’s reach relative to a headset. [Sections 5.1 and 7.2](https://ubicomplab.cs.washington.edu/pdfs/aura.pdf#page=7) use reference position to select among four regressors and reference-derived gravity in a separate 0.5° calculation. [Roetenberg, Slycke and Veltink](https://doi.org/10.1109/TBME.2006.889184) measured motion relative to a moving source. Our tests use no headset, no scoring truth in the updates and no error parameter fitted to either study.

<a id="bridge"></a>

## [68 · When the room still sees the block](https://romantrnt.github.io/object-tracking/?lang=en#bridge)

The object loses both optical streams for 2 s. It keeps a 100 Hz IMU and nine ranges at 10 Hz with 50 ms delay and 60 mm per-link SD. Add updates at 25 Hz with 20 ms lag. A direct pose has axis SD 4 mm and 0.18°. A second design uses the same accuracy for the room pose of B plus a local pose with 5 mm and 0.50° axis SD at a separation of 0.46–0.61 m. These are chosen independent Gaussian errors. The direct path requires one pose. The indirect path requires two synchronized poses, mounting calibration, a local sensor and power.

For block position b and orientation U, local vector d and rotation A, use `p = b + Ud` and `R = UA`. In the order block position, block rotation, local position, local rotation, the two block rows of the right-error Jacobian are `[I, −U[d]×, U, 0]` and `[0, Aᵀ, 0, I]`. Propagate `JΣJᵀ` including its cross terms. Insert late observations at capture and replay only through the current tick. A 60 ms aligned delay gives 8.29 mm median peak tip error. A 10 ms mismatch between factors gives 17.29 mm. Common occlusion erases the gain.

The [curves](bridge.json) are medians at each tick. [Rows](bridge.csv) summarize 64 independent draws of one trajectory. Take per-draw peaks for positions, wall, full rotation and beam direction. Use the final gyro bias error and RMS angular-rate error. Attitude alone changes these last two medians from 0.0983 to 0.0797°/s and from 0.5996 to 0.5979°/s. Only 6/64 tip paths pass. A 0.5° mounting slip raises the median peak wall miss from 32.57 to 51.98 mm.

<a id="coast"></a>

## [69 · When both optical references disappear](https://romantrnt.github.io/object-tracking/?lang=en#coast)

Keep the object ranges. Add the block rotation and gyro bias to make 21 error coordinates. The relative rotation update has first-order error `δθH − AᵀδθB`. Preserve cross-covariance through prediction, Joseph correction and both right-Jacobian resets. With a fixed relative pose the local link constrains a bias difference. The second gyro measures the block’s own motion. It cannot alone establish absolute yaw. Score the object marginal with 15 degrees of freedom at 3.49 s.

Use seed 6319 for the common [motion experiment](chain.md), 192745 for poses and 192747 for the second gyro. Subtract the room-only peak from the alternative peak within each draw. Resample 64 paired differences with replacement 20000 times using seed 192746. Quote the median and 2.5th and 97.5th percentiles of the bootstrap medians. This interval covers simulation noise for one trajectory. It excludes device, route and model uncertainty.

With block priors 0.10° and 0.05°/s the wall change is −2.19 mm [−4.35, −0.35]. At 0.50° and 0.25°/s it is +0.63 mm [−0.53, +1.34]. Understating the latter by a factor of 50 gives mean NEES 69.45. Prefer a direct independent view if available. Test the block where it can preserve an otherwise missing observation. [1280 paired trial rows](bridge-trials.csv) · [Implementation](bridge.py).

<a id="order"></a>

## [70 · One path, two clocks](https://romantrnt.github.io/object-tracking/?lang=en#order)

Yifeng Cao and Ashutosh Dhekne, [UTrack3D](https://doi.org/10.5281/zenodo.11496545), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We adapt stored example 2. [Importer and tests](order.py) · [paired coordinates in mm](order.csv). Use `python docs/order.py --from-archive UTrack3D-main.zip` for the optional raw step. It reads the stored MAT output and board logs without executing archive code.

Reconstruct elapsed seconds from sequence numbers and three board clocks, undoing a 40-bit wrap. Take the median relative epoch per sequence. Start with indices 140 and 2262, omit the last 266 and 2045 samples respectively. Use the released rigid alignment, marker 2 in axes (Z, −X, Y), means over each crop and intrinsic ZYX rotations of 4°, 5°, −3°. Retain 1,664 radio points and 2,555 reference points for shape. Interpolate the longer marker record for time queries without extrapolating.

Minimize the Euclidean distance over all reference points for each radio point. This statistic is invariant to any permutation. For the timing control keep the query clock running forward and reverse only the radio positions. At slot 1560 (20.102 s) the same-time miss changes from 10.19 to 362.87 mm. The alignment uses data from the evaluated trace and is unsuitable as held-out room calibration. The 100 ms shift tests a timing error, with no inference about actual transport latency.

<a id="winding"></a>

## [71 · Which cycle came back?](https://romantrnt.github.io/object-tracking/?lang=en#winding)

Use the same [Cao and Dhekne archive](https://doi.org/10.5281/zenodo.11496545) as on page 70. [Adapted phase samples](phase.csv) and [gap counts](winding.csv) retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Public inputs freeze the stored peak choices and relative times. Re-running peak identification can move a borderline case. In the 0.65 m/s, 4 mm, three-packet test, a separate extraction yielded 524 unique answers instead of 525. At packets 1110 and 1114 the first-board step changes from −4.072 to −4.097 mm. Its one-cycle alternative crosses the 70.997 mm bound.

Let δ be the wrapped phase step converted to millimetres by λ/(2π) at 3.993 GHz. Enumerate integers n with `abs(δ + nλ) ≤ 2000 v Δt + e` where v is in m/s, time in seconds and e in mm. The two path changes have opposite signs in a difference, so the worst absolute change can reach twice the travel. This bound assumes fixed antennas and a consistent path. The allowance is an experimental setting, without a probability guarantee.

Scan overlapping windows with five complete preceding packets and no natural gap through return. One answer requires one integer per board. A disagreement is a change exceeding λ/2 on at least one board relative to the full sequence. Neither agreement nor uniqueness establishes ground truth. At 12 hidden packets the shortest arc disagrees 266 times, adding the measured step to the extrapolated history 221 times and projecting the previous slope to the nearest cycle 97 times. The released update is also reconstructed on natural gaps in [order.py](order.py).

<a id="reentry"></a>

## [72 · After the curtain lifts](https://romantrnt.github.io/object-tracking/?lang=en#reentry)

[Simulation](reentry.py) · [filter](chain.py) · [180 configurations](reentry.csv) · [5,760 trial rows](reentry-trials.csv). Every configuration uses 32 draws with 415 requests at 10 ms intervals from 60 through 4200 ms. IR and the separate sweep pose arrive after 10 and 20 ms, ranges after 50 ms. Timing variants add 0–40 ms uniform discrete receipt jitter. [Configuration](reentry.py) lists the five seeds, motion rates, interruption boundaries and jitter seeds. One schedule per case is shared by all 32 draws. Two of nine ranges have +450 mm bias in the two corrupted modes. Recompute delayed innovations at capture time and replay the state and covariance.

Require an optical acquisition and `sqrt(trace(H P Hᵀ)) ≤ 20 mm` for the tip. Optionally require the latest received optical capture to be at most 80 ms old. The exact veto suppresses answers during the known gap. A retrospective control withholds the same number per draw just after the gap. Fixed waits use only a stale-to-fresh transition. With corrupted ranges and the 80 ms rule, 7,072 of 13,280 are emitted. The veto and a 70 ms wait each emit 6,848 with 88 and 1 errors respectively. Testing innovations at the range update emits 7,072 with no violations in this case.

Score an emission once if the centre or tip exceeds 20 mm or the 30 ms forecast misses the wall mark by over 50 mm. First output and fifth consecutive pass are measured from reopening. Missing answers reset a streak. The latter is an offline score against truth, with unconfirmed draws counted separately. The slow case reaches five passes by 160 ms in every draw yet later fails 43 times in 16 draws. A first streak cannot guarantee the rest of the stroke. The ideal signal is a synthetic control. None of the Wi-Fi recordings below carry matching optical labels.

<a id="channel"></a>

## [73 · Two minutes in an empty room](https://romantrnt.github.io/object-tracking/?lang=en#channel)

Julian Strohmayer and Martin Kampel, [Wallhack1.8k v1.0.1](https://doi.org/10.5281/zenodo.13950918) and [antenna study](https://doi.org/10.1109/ICIP51287.2024.10647666), 2024. We regroup and window the packet recordings, fit new classifiers and export [48 decisions by link and threshold](links-csi.csv). These adapted data retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Raw import](office_import.py) · [offline scoring](radio_checks.py).

L and N distinguish the line-of-sight corridor and a path through walls. B and P distinguish biquad and PIFA with reflector. After parsing 737,281 packet rows in 44 recordings, 7,535 of 7,543 whole seconds pass the 80-packet minimum and 125 ms gap test. Train on complete windows ending within the first 55% of each file. Evaluate windows beginning at or after 60% on a different link. Count walking with and without waving as motion. The denominator for each rate is the corresponding number of usable seconds, reported alongside total seconds.

Compare 128 extremely randomized trees (seed 12701) on 12 channel and signal-strength features with a ratio of median differences over five and one packets. The latter uses 52 amplitudes normalized by their RMS within a packet. Use a strict greater-than test. The source cut is 0.5 for the ensemble and the higher empirical empty P99 for the ratio. Refit only the cut using the first 120 seconds of the target empty file. The mean over 12 directions weights each equally. For the ratio, false positives fall from 2.41% to 1.24% and recall rises from 78.39% to 91.66%. This follow-up reuses the diagnostic suffix. Independent sites remain necessary.

[IEEE 802.11bf](https://standards.ieee.org/ieee/802.11bf/11574/) addresses WLAN sensing procedures and [interfaces](https://ieee802.org/11/Reports/tgbf_update.htm). A sensing exchange alone gives no assurance of host access to CSI, a classifier or calibrated 6DoF. Verify the actual [ESP32-S3 interface](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/wifi-driver/wifi-vendor-features.html), training field, gain and timestamp handling. The records here do not establish conformance to the amendment.

<a id="schedule"></a>

## [74 · The clock knows the answer](https://romantrnt.github.io/object-tracking/?lang=en#schedule)

Suraj Dubal, Sushma Vispute, Ayush Deshmane and Ganesh Ghumare, [ESP32 person presence](https://doi.org/10.17632/zycty7ksky.1), v1, 2026. The [one-second labels and predictions](schedule.csv) are an adaptation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Codes 0, 1 and 2 mean empty, present and moving. Present is a protocol label. All device timestamps are zero. Segment 17,008 rows by recording using relative host time. At least eight packets and a gap up to 250 ms including boundaries are required. All 994 whole seconds pass. Exclude 23 mixed and 133 unlabeled seconds.

Fit a decision tree on integer elapsed seconds alone. For the radio control use 128 trees with seven within-window summaries, seed 12701. Treat all 384 values as a vector, without assuming the byte order or an IQ layout. Compute normalized amplitude fluctuation, inter-packet change, concentration and log-gain variation. Training on recording 1 and testing on 2 gives 219/414 correct classes. The reverse gives 207/412. The short third recording contains only 12 empty seconds, evaluated twice and excluded from the three-class result. The script [office_import.py](office_import.py) recreates both office tests.

<a id="prism"></a>

## [75 · Where is the reflection?](https://romantrnt.github.io/object-tracking/?lang=en#prism)

Florian Euchner, David Kellner, Phillip Stephan and Stephan ten Brink, [ESPARGOS-0007 V1](https://doi.org/10.18419/DARUS-4973), 2025. See [Passive Channel Charting, Table I](https://arxiv.org/abs/2504.09924v2) and the [recording guide](https://espargos.net/datasets/data/espargos-0007/). Pages 75–76 use [adapted array geometry](receivers.csv), [bearings](bearings.csv), [planar estimates](radio_checks.json), [distances](prism.csv), [quiet scores](quiet.csv) and [alarm counts](trigger.csv) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We recompute projections and change the height, scoring time, calibration interval and output tests.

Four unsynchronized transmitters, four synchronized arrays of 2 × 4 elements and 53 complex channels per element. Scale each coefficient by `10^(RSSI/20)`. Per transmitter remove the two leading right singular vectors of the full walk, seed 12701. The first packet starts a group through one second later, including the boundary. Require all four sources. Keep the partial final group. Average each panel’s 4 × 4 horizontal covariance within transmitter and sum across transmitters. Apply forward–backward averaging. For a one-source MUSIC model choose the root z nearest the unit circle from inside. The angular measurement is `asin(arg(z)/π)` with heuristic weight `5 abs(z)^6`.

Fit XY by maximizing weighted cosines of angular residuals in each receiver’s forward and right axes. Start on a 100 × 100 grid and refine with an analytic gradient. Neither XY label enters the fit. Mean reference Z (−0.50978 m) and the full-record projection make this an offline reproduction. The 556 groups give mean 0.32213 m, RMS 0.49886 m, median 0.22715 m and P95 0.77479 m. The median time from mean packet to last packet is 492 ms before computation or display. Replacing mean reference Z with −0.50 m gives P95 0.77547 m. Do not choose the best height on the test data.

<a id="quiet"></a>

## [76 · A point in an empty room](https://romantrnt.github.io/object-tracking/?lang=en#quiet)

Use the same [ESPARGOS recordings](https://doi.org/10.18419/DARUS-4973) and original metre frame. Learn the two dominant modes per transmitter on empty seconds [30,90). Separate the question of motion from the spatial search. Summing the residual beam powers at −0.50 m on a 0.12 m grid with 0.04 m and 0.01 m refinements forces a location without a null hypothesis. All 2,605 empty test seconds have four transmitters and return XY. These are false coordinates by construction. They are not the thresholded detector’s false alarm count.

Compare adjacent packets from the same transmitter within one second and no more than 200 ms apart. Use the median of `1 − abs(xᴴy)² / ((xᴴx)(yᴴy))` per transmitter, then a median across four. Require a pair from each. Also test the fraction of energy after projection and RSSI variation. Set each threshold to the higher empirical P99 on 358 usable quiet seconds in [120,480). Score strictly above threshold on [500,3105) and all whole seconds from three other recordings. Invalid seconds break a streak and remain in the total. One quiet packet from an unknown transmitter is excluded and one robot packet is reordered by time within its second.

Residual power alone flags 1,215 of 2,605 later empty seconds. Decorrelation flags 26, including 26 separate starts. Two consecutive crossings suppress them here, but mark no standing seconds and also flag three seconds of robot movement. No synchronized hand, ray, optical outage or ground-truth visibility labels are available. Test the false-veto cost and additional delay on matched recordings before connecting this signal to the output policy.

### Optional packet imports

To reproduce the compact tables from the linked datasets, keep the [packet environment](requirements-raw.txt) separate from [report packages](requirements.txt). Tested with Python 3.13, Bash and protoc 36.2. Use an empty virtual environment and run from the project root. These commands rewrite only the derived tables. Make a copy first to compare against the supplied release.

Place the three ZIP archives in `data`. In `data/array` keep the V1 filenames from [DaRUS](https://doi.org/10.18419/DARUS-4973). The required record IDs are 378510 (spec.json), 378511 (empty), 378523 (human random walk), 378524 (standing) and 378526 (robot circle). The scripts verify file hashes. The [schema helper](record_schemas.sh) downloads just six [TensorFlow v2.20.0](https://github.com/tensorflow/tensorflow/tree/v2.20.0/tensorflow/core) definitions and their licence, checks SHA-256 and generates local protobuf bindings. To run offline, pass a second argument pointing to a source tree with those files. It needs no model, accelerator or radio.

```sh
python -m pip install -r docs/requirements-raw.txt
export OPENBLAS_NUM_THREADS=1
python docs/order.py --from-archive data/UTrack3D-main.zip
python docs/office_import.py data/wallhack1.8k.zip data/zycty7ksky-1.zip
bash docs/record_schemas.sh data/parser
PYTHONPATH=data/parser/generated python docs/passive_import.py data/array
```

Return to the report environment and rerun `python docs/order.py` and `python docs/radio_checks.py` before building. The [array importer](passive_import.py) checks record CRCs, dimensions and types. Solver rounding and platform-specific linear algebra can move a fit near an array. Compare distances and decisions alongside any file hashes. Embedded copies of adapted data in JSON, figures, PDFs and the site retain the cited dataset terms. No paper or original packet capture is bundled.
