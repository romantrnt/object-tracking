*93  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Is there a usable measurement before the next exposure?

[[Open shutter]] gave a reason to try a new renderer. I kept the readout model and its 0.68 px kernel frozen. [Independent rendering](../lab/history/development/90a-inverse.patch) · [Room conditions](../lab/history/development/90b-room.patch) · [Scorer](../lab/history/development/90c-score.patch) · [Image recovery and scores](../lab/history/development/91q-room.log). The [new image bank](../lab/results/XI-002/manifest.json) uses inverse sampling and a 17-tick phase shift. It includes the completed solo controls. The pilot and final tables have different denominators.

[Capture scores](../lab/results/XS-002/counts.csv) were promising for one device, worse for the other. The [cost](../lab/results/XS-002/cost.csv) made a serial full search implausible even at 25 Hz. Most time went to looking for contrast on a noisy synthetic background. I tested a cheaper proposal stage *before* asking the filter to hide this delay.

### Keep the input fixed

1. [Plan and proposal](../lab/history/development/93a-window.patch) · [Pilot](../lab/history/development/93a-window.log). Predicting a small rectangle from the previous pose would exclude an unannounced arrival. Threshold a reduced image instead. A blank image, dense noise, duplicated IDs, strangers and both registered symbols appear in the controls.
2. [Direct C integral](../lab/history/development/93b-integral.patch) was [slower](../lab/history/development/93b-integral.log). In 69 paired fits the median rose from 9.40 to 11.06 ms. [Cubic interpolation](../lab/history/development/93c-table.patch) brought it from 8.67 to 4.43 ms on the second pass. [Check](../lab/history/development/93c-table.log). Max derivative deviation $2.04\times10^{-12}$ over 100,000 tested points, largest corner change below $2.28\times10^{-13}$ px in this probe.
3. The [first scorer](../lab/history/development/93d-reader.log) failed on a missing norm import. [Correction](../lab/history/development/93e-compare.patch) · [Pilot](../lab/history/development/93e-compare.log) · [Complete runs](../lab/history/development/93f-room.log). [[Camera service]] gives the transfer failure on real images.

```bash
bash experiments/markers/setup.sh
python experiments/markers/independent.py XI-repeat
python experiments/markers/independent_score.py XI-repeat XS-full
bash experiments/markers/blur.sh
python experiments/markers/compiled.py
python experiments/markers/windowed.py XI-repeat XR-repeat
python experiments/markers/independent_score.py XR-repeat XS-crops
python experiments/markers/grid_contrast.py TV-001 GU-repeat
```

The last command uses the separate TUM VI run and source archives from [[Printed border|the board study]]. The wall score above belongs to capture time. [Delayed observations](../lab/history/development/93g-latency.patch) preserve the current exposure clock and change completion time. [Regression](../lab/history/development/93g-latency.log) retained all 1,600 previous DX records byte for byte. The next question is what the application can draw after delivery.
