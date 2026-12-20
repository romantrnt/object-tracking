*79  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Load a real detector before assuming every exposure has a code

Wang and Olson used much larger tags in the real mosaic test. [Page 5, Fig. 8](../lab/reading/AprilTag-2.md#page-5). The [first locator](../lab/history/development/79f-april.log) crossed a line break. After [narrowing the text anchors](../lab/history/development/79g-anchors.patch), the [copy check](../lab/history/development/79g-anchors.log) counted six new PDF highlights. [[Sources]] links the original and the implementation.

I built AprilTag 3.4.5 under a private build directory. [Build](../lab/history/development/79a-library.log) · [first adapter](../lab/history/development/79b-probe.patch) · [raw corner outputs](../lab/history/development/79b-probe.log). OpenCV and the native decoder identify the same upright bitmap but choose different starting corners, winding and pixel origins. The first rotation test failed because I shifted the expected corners in the wrong direction. [Failure](../lab/history/development/79c-images.log) · [change](../lab/history/development/79d-order.patch) · [retest](../lab/history/development/79d-order.log). Canonicalize the native corners in order 1, 0, 3, 2 and subtract half a pixel from each coordinate. Check both IDs under all four rotations.

## Why did the second target disappear?

The small pilot returned a spurious unregistered 211 in [camera 4, tick 42](../lab/results/MI-check/s2-60-1-APRILTAG_36h11-detected.csv). I added empty controls, input image hashes and a contrast setting to the [main sweep](../lab/history/development/79e-decode.patch). At the first resolution the centreline decoder never read 42. A shared-packet fault was one possibility. A difference between patterns, or a change in projected scale, would survive a solo test.

```bash
bash experiments/markers/setup.sh
python experiments/markers/images.py MI-repeat
python experiments/markers/counter.py MC-repeat
OT_RUN=PL-repeat python experiments/markers/codes_plot.py
```

The [exchange experiment](../lab/history/development/79h-exchange.patch) retained seed 184273, camera, subpixel phase, noise and the other trajectory. I registered the codes in both assignments and removed one plate at a time. The original shared image hashes matched the corresponding already completed sweep cases. [Run](../lab/history/development/MC-001.log) · [seal](../lab/results/MC-001/manifest.json) · [chart code](../lab/history/development/79i-chart.patch).

On the near path the native decoder passed 147 of 200 with code 17, six with 42. These counts persisted when the other device was removed. See [[Optical code budget]] for the OpenCV control. The full [MI-001 sweep](../lab/results/MI-001/setup.json) was still running when this row was recorded. Next separate printed identity, pose and wall error under matched detector inputs.
