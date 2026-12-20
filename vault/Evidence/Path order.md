*Secondary analysis   /   Phase differences   ·   [[48 A path without time]]*

# The same curve can be eight seconds late

An ink trace can have the right shape while the live point goes the wrong way. Consider UTrack3D example 2. At **13.013 s** the nearest optical point was at **21.025 s**. The two were only 5.02 mm apart. Pairing by elapsed time instead gives 9.31 mm at this sample. The eight-second discrepancy belongs to the choice of reference point. It is **not measured hardware latency**.

![[path-order.svg]]

*Fig. E6 · The fixed spatial registration from the released example. At 20.102 s the recorded order gives 10.19 mm and reversing the radio points gives 362.87 mm. Left, the dashed red line projects the 3D miss into XZ. Right, distance in three dimensions. Colour marks an instrument at left and an ordering at right. Derived from [Cao and Dhekne, 2024](https://doi.org/10.5281/zenodo.11496545), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

## Which error belongs to the task?

Score the same 1,664 estimates. Keep their timing slots, the coordinate transform and the optical sequence fixed. The reversed trace is an **artificial control**. A second control delays the estimate by 100 ms, implemented by comparing it with a reference 100 ms later.

| Registered test 2 | Recorded P90 | Reversed P90 | Recorded above 20 mm |
|---|---:|---:|---:|
| Closest point anywhere | 14.63 mm | 14.63 mm | 19 |
| Equal elapsed time | 16.35 mm | 340.15 mm | 42 |
| Extra 100 ms | 27.12 mm | 341.17 mm | 460 |

The [released evaluator](https://github.com/yifeng361/UTrack3D/blob/d3e36b5bcde310cb2da8e06e4f2facb90016f7ee/matlab_analysis_scripts/evaluate_accuracy_ae.m#L164-L207) translates both crops to their own centroids. It minimizes the mean distance to a set over $11^3$ candidate rotations. It scores each estimate independently,

$$
d_i=\min_j\|R(x_i-\bar x)-(y_j-\bar y)\|.
$$

Permuting the $x_i$ permutes the error list. Only 962 of the 2,555 reference points win a match. The selected reference frame goes backwards 42 times. Changing the query direction gives 13.78 mm P90. For a path, report both directions. For a live pointer, require a physically dated reference.

**Times.** Sequence numbers index the radio slots. Unwrap the microsecond counters with the device wrap interval used by the archive. Subtract each board's start, take the median per sequence and use the exact crops. Treat the two crop starts as elapsed time zero. The radio span is 21.429 s and the optical span is 21.283 s. Interpolate in the full 120 Hz record beyond the crop if needed. Do not stretch time to match endpoints. This convention measures sensitivity. A common hardware trigger was unavailable. See [[Clock alignment]].

**Coordinates.** The supplied reference uses CSV columns 15–17 (one-based), the second marker group. The axis map $(z,-x,y)$ changes handedness before the fitted proper rotation. The chosen grid angles are $4°,5°,-3°$ in intrinsic ZYX order. The marker and the radio phase centre may have different lever arms. No independent transform to an absolute room tip is available.

## Freeze the fit before the test

![[path-holdout.svg]]

*Fig. E7 · The same radio estimates compared with two registrations. Shading separates the first 40% from later samples by at least 1.25 s. A rigid transform and constant time offset fitted to the full record can use the very data being scored. The early fit cannot. Different motions and infrastructure preclude ranking receiver counts. Same source and licence as E6.*

For an alternative scoring rule, fit a rotation, translation and one time offset to paired points. Search ±600 ms around the supplied start alignment, refine locally, and forbid scale or clock-rate changes. The separation exceeds both directions of the offset search plus interpolation support. Perturbing later samples did not change the early fit. Both scores below use the **same later samples** of each replay.

| Replay | Train | Later | Full fit P90 | Early fit P90 | Early fit peak | Above 20 mm |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 242 | 267 | 42.86 mm | 54.77 mm | 62.86 mm | 76 |
| 2 | 665 | 902 | 15.79 mm | 21.62 mm | 27.87 mm | 177 |
| 3 | 456 | 587 | 7.99 mm | 21.64 mm | 29.31 mm | 104 |

A 20 ms shift either side of the early fit changes example 2's later P90 to 22.78 or 21.04 mm. Unknown timing, limited early excitation, registration and sensor errors coexist. A physical experiment should observe a separate synchronization edge and a calibrated marker-to-antenna transform. See [[Field protocol]].

## Scope of the original experiment

Cao, Dhekne and Ammar reported about 9 mm P90 for two example paths over a 1.5 × 0.8 × 0.8 m desk. The released clips have their own crops and initial positions. Their mapping to those figures is unconfirmed. The authors' paper distinguishes the first absolute fix from tracking a change. In Table 3 acrylic and wood give 16 and 13 mm P90. With a human obstacle they still saw a channel response but lost tracking. Metal could remove the response. No moving-fabric result follows. Compare [[Radio quality]] for a different class of receiver.

[Reference copy](../lab/reading/UTrack3D-MobiSys24.md#page-8) · [Configuration and transforms](../lab/results/channel/dataset.json) · [Receiver epochs](../lab/results/channel/epochs.csv) · [Frame pairs](../lab/results/channel/correspondence.csv) · [All scores](../lab/results/channel/score.csv) · [Notebook](../lab/notebooks/27-Order.ipynb) · [3D replay](../lab/results/rerun/order.rrd) · [[Instrument gallery]]

[[Phase continuity]] checks the pulse that follows a rejected pair and the effect of using a forecast to unwrap it.
