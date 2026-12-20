*Deployment    /    Public CSI recordings    /    New analysis*

# Two minutes of local data

![[air-thresholds.svg]]

*Figure 3. Left, the same trained tree ensemble and test suffix with a different decision level. Each row is a directed transfer, ordered by the original false positive rate. Right, a separate action-only corpus. Entries show the percentage of valid one-second windows that trigger the unadapted tree, averaged equally over clips. These two panels have different denominators.*

## Change the threshold alone

[[Device-free motion]] reported high ROC area but high false alarm rates on a new link. Evaluate calibration separately. Preserve the source weights. Fit the P99 level using only the first 120 elapsed seconds of the target **known empty** file, 119 or 120 valid windows. Never look at the walking files or held suffix to set a threshold. Since the suffix has already served as a diagnostic, this follow-up is exploratory.

| One second · mean over 12 link changes | False positive rate | Motion recall | Balanced accuracy |
| --- | ---: | ---: | ---: |
| Tree, cutoff 0.5 | 28.96% | 92.66% | 81.85% |
| Tree, local P99 | 1.76% | 92.43% | 95.34% |
| Lag ratio, source P99 | 2.41% | 78.39% | 87.99% |
| Lag ratio, local P99 | 1.24% | 91.66% | 95.21% |

The mean hides tradeoffs. For NB → NP, raising the vote threshold from 0.50 to 0.908 lowers false flags from 94 to 1 in 242 empty seconds. Correct motion flags fall from 497 to 474 out of 499. Across transfers, local tree recall bottoms out at 57.5%. For some links local calibration adds false alerts. Only four distinct target recordings support these 12 comparisons. Obtaining a known-empty interval itself requires a protocol.

## Transfer to another chip family

Use each of the four source models unchanged on [[Room transfer|ESP-Fi HAR]] after validating its raw receiver clock. The time base has a median packet interval near 10 ms. We extract magnitude and time differences, omitting identifiers. The C3 provides 52 complex pairs per row. We have no calibration that equates its bins or gain with the S3 LLTF layout. Of 21,656 one-second windows across 2,236 distinct eligible clips, 21,540 pass the packet rules.

The tree marks 24.4–43.4% of each clip on average, depending on the training link. The lag ratio marks 21.8–40.2%. The rooms, activities, chip, firmware and antenna setup change together. No stationary baseline or second-level motion truth exists here. These rates measure output behaviour only. There is **no identified chip effect**, transferable precision or occupancy sensitivity in this comparison.

## What the receiver clock changed

Across all 2,240 raw records, 22,548 of 2,186,169 packets repeat receiver ticks, signal values and RSSI. In all 462 affected files the duplicates are confined to a suffix cycling the preceding ten ticks. Removal restores a strictly advancing clock in every file. The published matrices agree with the first 950 magnitude rows within $2.85\times 10^{-14}$. Consequently 16,876 repeated rows are in the fixed-size matrices. Whether this is deliberate padding is unknown.

| Dynamic seven-code model, joint holdout | Correct / 2,236 | Accuracy |
| --- | ---: | ---: |
| Original matrix after four clip exclusions | 1,065 | 47.63% |
| Stop before a repeated suffix, at most 950 | 1,072 | 47.94% |
| First 741 rows for all clips | 1,115 | 49.87% |

These comparisons retrain the model. The common 741-row length is the shortest clean file, chosen after inspection. Changes include observation duration and spectral resolution. There is no proof here that padding alone caused a particular score. [[55 Receiver clock audit]] links the clocks, sensitivity checks and predictions.

**Implication**  A locally calibrated room-motion indicator is a defensible candidate for a consented physical study. [[Blackout indicator]] provides no evidence that adding a synchronous motion veto helps the current tracker.

Recalculate in [29-Channel](../lab/notebooks/29-Channel.ipynb). See [[Instrument gallery|the running application]].
