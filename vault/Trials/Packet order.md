*Experimental data    /    ESP-Fi HAR   ·   SQ-001*    ·    [[Radio images]]    ·    [[Room transfer]]

# What does packet order buy?

An activity can have a sequence as well as a spectrum. Try the same 2,236 clips twice, first keeping the order and then destroying it independently inside each clip. Refit on both versions. Which differences persist when the training data contain neither the test site nor the test participant?

![[sequence-order.svg]]

*Rows are the four recorded sites and columns the eight anonymous participants. Each cell contains 68–70 trials. Both panels evaluate the same joint exclusion. The independent within-clip permutations keep the 52 subcarriers of each packet together.*

| Prefix and method | New person and site | Familiar conditions, new repetitions | Wrong labels, joint split |
|---|---:|---:|---:|
| 100 · trees | 339 / 2,236 | 558 / 2,236 | 16.46% |
| 100 · MiniRocket | 338 / 2,236 | 597 / 2,236 | 15.21% |
| 741 · trees | 1,115 / 2,236 | 1,833 / 2,236 | 15.25% |
| 741 · MiniRocket | 1,242 / 2,236 | 1,857 / 2,236 | 14.27% |
| 741 · MiniRocket, shuffled time | 504 / 2,236 | — | 13.91% |

**Measured result.** Joint accuracy on the full available prefix rises from 49.87% to 55.55%. MiniRocket alone is right on 529 paired cases and the tree model alone on 402. Give every site–participant cell equal weight. The difference is +5.69 percentage points, with a 95% sensitivity interval of [−2.89, +15.36]. A general advantage over trees remains unresolved. In contrast, order versus shuffled time gives 873 wins against 135 losses, +33.01 points [27.13, 38.57]. The weakest ordered score is still only 28.57%.

### What was compared

Use the first 741 packet rows shared by all distinct, clean prefixes in [[Local radio calibration]]. Use the first 100 independently for an early prediction. Each prefix is standardized jointly over its time and channel values, with no information from the suffix. For the dynamic features use 128 trees. For the temporal model use aeon 1.7.0 multivariate MiniRocket, 9,996 transformed features, training-fold scaling and ridge classification. The wrong-label control permutes training labels before fitting the classifier. It is one control draw per fold. Uniform guessing for seven classes gives 14.29%.

A cell excludes the union of one site and one person in training, then tests their intersection. The 32 cells cover the file set exactly once. Ten thousand bootstrap draws independently resample site and participant indices, reusing the same matrix of predictions for paired differences. This measures sensitivity to these sites and participants. It omits uncertainty from refitting. Median full-prefix fold time was 29.82 s for the transform and readouts versus 1.04 s for the trees and controls on this CPU. The timing includes training, so it cannot stand in for online latency.

The shorter prefix produces roughly chance performance under joint exclusion. The recording has clip boundaries, seven numeric labels, a disputed label key, one receiver family and no synchronised tool poses or loss flags. A recognized body movement cannot tell which device should stop. Compare [[One signal for two tools]] and the [[Passive deadlines|arrival-time analysis]] on separate signals. No device-free measurement from this test enters the tracker.

[Plan](../lab/experiments/sequence/plan.md) · [conditions](../lab/results/SQ-001/setup.json) · [decisions](../lab/results/SQ-001/decisions.csv) · [all cells](../lab/results/SQ-001/cells.csv) · [[89 The missing controls|Independent verification]] · [[Sources#Device-free radio · packet and trial evidence|Source and licence]].
