*90  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Does a better corner estimator replace a faster exposure?

The early discovery run in [[81 Read the whole square]] used a short shutter and a known blur. To avoid a comparison built around that choice I kept the loss, blur, iteration limit and rejection tests fixed for the remaining [conditions](../lab/experiments/markers/transfer.md). The main measurements ran while the later analyses were in progress. This entry closes the unfinished series from [[80 A small residual]]. No earlier frames were regenerated to supply a date.

- [MI-001](../lab/history/development/MI-001.log) sealed twelve conditions at seed 184273. The [camera record](../lab/results/MI-001/setup.json) fixes shifts and capture ticks. [420 blank controls](../lab/results/MI-001/empty.csv) gave zero decodes. Across the 25,200 main [reader calls](../lab/results/MG-001/load.csv) there were 26 out-of-register detections and zero repeated IDs within a reader and view.
- [MG-001](../lab/history/development/MG-001.log) replaced a partial table for interpretation. I retained both. The final digest refers to [all input files](../lab/results/MG-001/layout.json). 38,105 of 50,400 requests produced poses. This denominator spans algorithms and optical settings. It is not a frame rate.
- [Higher sampling](../lab/history/development/MW-four.log) · [Longer exposure](../lab/history/development/MW-five.log) · [Both changes](../lab/history/development/MW-six.log) · [Figure code](../lab/history/development/90d-shutter.patch). See [[Open shutter]] for the full table. At 3600 px and 1 ms the native reader tied the most expensive estimator. With 8 ms the latter recovered 181 useful wall outputs from 400 requests. A fourfold increase in pixel count did not remove motion blur.

```bash
python experiments/markers/images.py MI-replay
python experiments/markers/measure.py MI-replay MG-replay
bash experiments/markers/windows.sh MI-replay r4:4:1:april r5:2:8:april r6:4:8:april
OT_RUN=PL-six python experiments/markers/shutter.py
```

The figure reads the six frozen MF tables. For an audit of a rerun, compare the new tables with the linked originals before rendering. Timing columns vary with load.

## A second optical model

I [wrote a separate inverse sampler](../lab/history/development/90a-inverse.patch) and [fixed the comparison](../lab/experiments/markers/challenge.md) before scoring. Seed 72691, motion phase shifted 17 ticks. [64-frame pilot](../lab/history/development/90a-inverse.log). The first version blurred the gain within a patch and rounded the outside separately. I [matched the background blur and trimmed the padding](../lab/history/development/90b-room.patch) before starting [XI-001](../lab/history/development/90b-room.log). The pilot is a software check. Its measurements are excluded from the result table. The full run includes those four timestamps using the corrected renderer. [Stereo scorer](../lab/history/development/90c-score.patch) · [Pilot verification](../lab/history/development/90c-score.log)

The next checks are exposure delay, unequal lighting, actual search time and a reference outside either renderer. The [authors’ AprilTag examples](https://www.mucar3.de/icra2020-apriltags/) opened, but the linked dataset returned HTTP 403. The [TUM VI calibration plan](../lab/experiments/markers/camera_grid.md) uses a different public stereo target. I will test agreement with its published dimensions, retaining cases the module fit rejects.
