*85  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Test the proposed safety signal before building a receiver

**Observation, 20 December 2026.** The comparison in [[Presentation time]] left nine out-of-budget answers among 30,528 synthetic outputs forecast 10 ms ahead. Their timing matters more than another aggregate count. A movement classifier in [[Radio images]] has neither the labels nor the synchronization to test a blackout cue directly.

### 01    Recover the missing times

[PG-001](../lab/results/PG-001/setup.json) instruments six existing DX-001 schedules with the same seeds, forecast, visits and timing. The older export contained all scores and a timeline for draw zero. Recover all 32 timelines per device and verify every issued count, failure count and per-draw maximum for centre, tip and wall against [the previous export](../lab/results/DX-001/per-draw.csv). This reconstruction adds no independent trials. [Diff](../lab/history/development/85a-at-use.patch) · [checks](../lab/history/development/PG-001.log).

### 02    Which of the errors could a blackout veto catch?

Use an intentionally favourable timing assumption. The blocked state is known exactly at presentation. Veto just the affected device or veto both. Keep every computation upstream of the presentation decision unchanged. Compare lagged versions, all 799 nonidentity circular shifts and equal-count retrospective selection. [Diff](../lab/history/development/85b-foreign-veto.patch) · [log](../lab/history/development/85b-foreign-veto.log) · [all failures](../lab/results/PC-001/errors.csv).

In the mixed schedule, seven failures occur between 100 and 150 ms of the session and two at 3.70–3.71 s. Both signals miss every failure. The room rule sacrifices 3,840 correct outputs. The local signal sacrifices 320. The difference is the entire 1.10 s local loss times 100 Hz times 32 draws, charged to the other device. A 100 ms delay appears to rescue two errors. It also masks the return and many valid samples. Inspect [[One signal for two tools]] for matched controls.

### 03    Freeze a competing rule and change the frame

Choose a 20 ms extra acquisition wait and a separate 7 mm limit on the square root of the predicted tip covariance trace at the producer. These choices follow PC-001. [Freeze the choices](../lab/experiments/paired/guard.md) · [plan checksum](../lab/history/development/85c-holdout-plan.log). Change the motion phase by 170 ms, reverse the isolated loss, use paired seeds 6847291 and 4193711, and draw 64 new realizations. Change the shared frame, then correct it from external control points with survey seed 999523. [Source changes](../lab/history/development/85d-held-frame.patch) · [execution](../lab/history/development/GH-001.log) · [conditions](../lab/results/GH-001/setup.json).

With both devices present and the frame exact, 21 errors disappear at the cost of 875 additional correct samples under the extra wait. With one device leaving twice the numbers are 30 and 1,122. Both rules fail when optics agree in the wrong frame. The comparison uses new draws from the same motion model. It cannot establish a physical bound.

### 04    Try to disprove the correction

A poor fit could be obvious from calibration residuals. [[Check points]] shows how that test fails. Read [Fitzpatrick, West and Maurer](../lab/reading/Fitzpatrick-1998.md) and verify the predictions from two independent expressions. The manuscript text extraction failed on its Type 3 glyphs. I read the 16 rendered pages, located seven passages by coordinates and visually inspected each highlight. [Annotation patch](../lab/history/development/85e-target-risk.patch) · [log](../lab/history/development/85e-target-risk.log).

A discrepancy between 39.06 mm from 64 clustered fits and 42.31 mm from the formula warranted a larger check of the transform alone. A second solver using batched SVD across 4,096 fresh fits gives 41.90 mm. [Code](../lab/history/development/85f-target-error.patch) · [log](../lab/history/development/85f-target-error.log) · [54 targets and predictions](../lab/results/GR-001/expected.csv).

```sh
python experiments/paired/display_cache.py PG-local
python experiments/paired/cue_pair.py PG-local PC-local
python experiments/paired/guard.py GH-local
python experiments/paired/registration.py GH-local GR-local
```

The first command needs the DX-001 per-draw archive. The last pair can run independently. Software time and hardware geometry remain separate. Next carry the test to measured image coordinates and check how often each device can supply a usable observation.

**Figures.** After a workstation interruption, the checksums for PG-001, PC-001, GH-001 and GR-001 were in place. The plot program had not started. [First plots](../lab/history/development/85g-guard-figures.patch) crowded the bottom-left target. I moved the contour labels, dropped the outer label near the frame and separated the zero counts from their axis. [Final change](../lab/history/development/85h-labels.patch) · [final files](../lab/results/PL-007/figures). The contours use the theoretical expression. The bars use the independent simulated fits.
