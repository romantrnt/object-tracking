*71  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# One range burst, two clocks

A packet can be correct about the past and have almost no value now. [[70 A finite replay window]] proposed testing the value of the same packet when optics are clean, missing or back. [[Display prediction]] separates present tip from a future wall hit.

## Controls

The [receiver](../lab/experiments/retention/receiver.py) restores the state **before** the earliest new observation and replays the retained IMU and measurements in capture order. Samples at the exact limit are admitted. [Tests](../lab/experiments/retention/fixtures.py) matched all 10,080 emitted batches of three draws to a full history restricted to the same admissions. Maximum state and covariance-factor difference was zero. Duplicate, malformed, future and expired packets left the result intact. [Test log](../lab/history/development/70b-window.log) · [diff](../lab/history/development/70b-window.patch).

```bash
export OT_RUN=dev
. tools/env.sh
python experiments/retention/fixtures.py
python experiments/retention/sweep.py RT-001
```

Use a new `RT-` identifier to repeat. [Source change](../lab/history/development/70c-sweep.patch) · [log](../lab/history/development/70c-sweep.log) · [configuration](../lab/results/RT-001/config.json) · [checksums](../lab/results/RT-001/manifest.json) · [synthetic sensors](../lab/results/RT-001/sensors.npz) · [truth](../lab/results/RT-001/truth.npz).

## When a burst arrives

On each of 32 paired draws, compare the present tip with and without **one** burst, holding everything else fixed. Negative differences help. Seed 6319. The intervals resample whole pairs 5,000 times with seed 7802. They are pointwise, exploratory intervals. Eighty or more adjacent poses do not constitute eighty independent trials.

| Visibility at receipt | Capture → receipt, ms | Ranges | Median paired change in mm | 95% interval in mm |
|---|---|---|---:|---:|
| Clear | 2500 → 2700 | Clean | −0.006 | −0.019 to 0.005 |
| Both paths lost | 2500 → 2700 | Clean | −2.51 | −4.10 to −0.31 |
| Both paths lost | 2500 → 2700 | Two biased | +27.76 | +21.09 to +28.82 |
| Both paths lost | 2500 → 2700 | Biased, gated | −1.78 | −3.51 to +0.43 |
| Restored | 3400 → 3600 | Clean | +0.021 | approximately 0 to +0.045 |

The clean mid-gap burst helped 22 draws. Three crossed below the tip limit and **two crossed above** it. With two ranges biased by +450 mm, 16 crossed above it. [270 comparisons](../lab/results/RT-001/bursts.csv) · [8,640 pairs](../lab/results/RT-001/burst-draws.csv).

## With the whole stream

For drops from 1.50 to just before 3.50 s, retaining 20, 50, 80, 120, 200 and 280 ms admitted 0, 7, 11, 16, 17 and 20 clean bursts. Median per-draw peak tip errors in mm were **53.11, 36.64, 37.78, 34.59, 34.93 and 31.99**. More history did not improve every peak. The paired median change at 280 ms was −19.74 mm [−28.45, −7.40]. Only 3 of 32 peaks stayed within 20 mm. The second seed and a separate slower motion gave 1 of 32 each. Unscreened biased radio drove the first median to 343.85 mm. The gate brought it to 34.98 mm.

The illustrative release rule exposed 7,072 of 13,440 requested samples in that loss case. 6,368 requests were withheld. Of the issued samples, 83 failed the joint centre, tip or projected wall threshold with biased radio, zero with clean or gated radio in this set. A strict rule can hide the part of the trajectory one most wants to see. [[Five consecutive outputs]] addresses recovery.

[Conditions](../lab/results/RT-001/summary.csv) · [per draw](../lab/results/RT-001/draws.csv) · [admissions](../lab/results/RT-001/messages.csv) · [trace](../lab/results/RT-001/time.csv). The sweep assumes zero CPU time. Next, time the processing path for a single tracked body under a display deadline.
