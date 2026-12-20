*101  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Can one quiet log explain a two-second outage?

[[92 Window boundaries]] defined the Allan test before the data finished transferring. A long stationary recording can check units and scales. It can also separate the effect of a stale initial correction from white noise, provided we keep the initial conditions explicit.

### Complete the recording
[First 34 blocks](../lab/history/development/92b-source.log) · [Resume change](../lab/history/development/96g-transfer.patch) · [Range test](../lab/history/development/96g-transfer.log) · [Boundary check](../lab/history/development/96h-range.log) · [Completion](../lab/history/development/96i-resumed.log). The first download stalled at block 34. I stopped that transfer, retained the completed blocks and made partial byte ranges resumable. The final MD5 matches the publisher. The reassembled stream is 5,117,720,464 bytes, SHA-256 `be597cac0117a8ed810b62c813ef15accd705900dfc4c013cafe66aa2b48f719`. No gap above 7.5 ms. [Block ledger](../lab/results/AV-001/blocks.csv) · [Cadence](../lab/results/AV-001/cadence.csv).

### Separate two assumptions
[Full run](../lab/history/development/96k-deviation.log) · [Window count and deviation](../lab/results/AV-001/oadev.csv) · [Fits](../lab/results/AV-001/fit.csv). At fixed slopes three coefficients agree within 1%, one differs by 4.06%. Free slopes give a different account of long windows. A close coefficient alone is weak evidence for the noise law.

[Second experiment](../lab/history/development/101a-rest.patch) · [Log](../lab/history/development/101a-rest.log) · [Calibration and split](../lab/results/BA-001/setup.json). Retain measured rates. Simulate removing the constraint that the assembly is still. In 3,198 later two-second intervals the temperature model exceeded 20 mm 2,793 times, even with a perfect initial state. A recent rest mean never crossed 20 mm here. Replacing local timestamps with nominal time moved P95 by less than 0.001 mm. [All horizons](../lab/results/BA-001/stats.csv) · [Paired intervals](../lab/results/BA-001/draws.csv.gz) · [[Stationary drift]].

```bash
d=development/markers
python "$d/static_source.py"
python "$d/allan_wheel.py"
python "$d/static_allan.py" AV-repeat
python "$d/static_coast.py" AV-repeat BA-repeat
OT_RUN=PL-static python "$d/stationary_plot.py" AV-repeat BA-repeat
```

No random draws in either full-record analysis. Exact zero, 0.25 m/s² along X and 90° yaw over two seconds are integration controls. [Figure code](../lab/history/development/101b-figures.patch) · [Figure manifest](../lab/results/PL-014/manifest.json). The practical question for [[Field protocol]] is how much verified stillness precedes each stroke, how the temperature changes on remounting and what happens when a stationary detector fires in slow motion.
