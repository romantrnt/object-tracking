*Methods   /   Empty, present, moving   /   [[Device-free motion]]*

# What does the clock know?

**Every second scored correctly without a single radio sample.** In [Dubal & Vispute’s ESP32 release](https://doi.org/10.17632/zycty7ksky.1), the two complete recordings repeat the sequence and its timing. A decision tree on session-relative time learns the schedule in one recording and transfers to the other. This is a deliberate negative control. It says nothing about which features the authors used.

![[presence-time.svg]]

*Fig. 1.* A. Columns give recording time. White gaps are excluded intervals. Below the line, four predictors trained on session 1 see session 2. B. A response during an empty second is a false alarm. The same response during a still or moving second counts as detection. “Still” is the published `present` condition. These labels describe the protocol, with no independent reconstruction of body motion.

## What remains after removing time

Use 128 extremely randomized trees (seed 12701) with only seven within-second features. Normalize the absolute 384-vector by its Euclidean norm. Measure its variation about the mean, residual percentiles, concentration and dissimilarity between adjacent packets, plus log-gain fluctuation. Do not infer IQ layout from the length. Of 17,008 rows, 8,516 have values outside signed byte range. All receiver timestamps are zero. One receiver, one channel, host clock only.

| Train → test | Correct three-way | Mean recall | False occupied | Alarm starts | Still found | Moving found | Binary balanced accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 → 2 | 219/414 | 52.42% | 47/147 | 29 | 120/134 | 125/133 | 79.89% |
| 2 → 1 | 207/412 | 49.45% | 40/147 | 15 | 69/133 | 118/132 | 71.68% |

Pool predicted `present` and `moving` for the last five columns. Count consecutive false alarms within uninterrupted empty spans as one start. The short third recording contributes **only 12 empty seconds**. The two fits each issue false alarms in 8 and 9 of those seconds, respectively. Do not mix that check into a three-class score.

The clock control scores **414/414** and **412/412**. Rotate its decisions over the scored slots to break alignment. Accuracy ranges from 0 to 1 with a median of 0.25. These rotations omit transition gaps and preserve the periodic schedule. They are diagnostics, not independent trials or a significance test.

## Denominators and the next collection

Use whole consecutive seconds from each session start, at least eight packets and at most 250 ms between host times including edges. All 994 complete seconds pass. Exclude 23 mixed and 133 unlabeled seconds from scoring. The complete sessions supply 826 labeled seconds and the short negative supplies 12. Fractions at the end of each session are out of scope. Recording-level splits alone cannot distinguish the schedule from generalization. Randomize dwell and order, reserve independent rooms and people, and record long quiet negatives. Test simultaneous targets separately. See [[Room transfer]] and [[Local radio calibration]].

[Archive](../lab/DATA.md#wireless) · [Intervals](../lab/results/wifi/presence-intervals.csv) · [All slots](../lab/results/wifi/presence-bins.csv) · [Decisions](../lab/results/wifi/presence-decisions.csv) · [Scores](../lab/results/wifi/presence-scores.csv) · [Rotations](../lab/results/wifi/presence-shift.csv) · [Provenance](../lab/results/wifi/presence.json) · [[58 The clock control]]

[[An empty room]] tests a different receiver against 2,605 quiet seconds and an optical reference for the person and robot.

[Refit the time-only classifier](../lab/notebooks/32-Presence.ipynb) using each session in turn.
