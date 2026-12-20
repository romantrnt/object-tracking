*TUM VI    /    TV-001 → GV-004, 005, 006 → GB-001*    ·    [[Printed border]]    ·    [[91 Read the border]]

# The square has a known size

The two fisheye images let us test scale directly without estimating a board pose. Unproject each accepted corner with the supplied equidistant calibration. Express both bearing lines in camera 1 and take the midpoint of their closest points. Require positive range on both rays for all four corners. The 88 mm side and 114.4 mm spacing of adjacent codes are **scoring inputs only**. Absolute pose in a surveyed room remains unknown.

For each stereo tag use the mean of the four absolute side-length errors. P50 and P95 below describe these per-tag errors in millimetres. Counts show the observation cost. The two sequences contain 337 and 879 stereo exposures. Several tags in one image share errors.

|Sequence and decoder|Rule|Stereo tags|Frames|P50|P95|
|---|---|---:|---:|---:|---:|
|cam3 · AprilGrid|Raw|4,772|331|0.370|7.050|
|cam3 · AprilGrid|Subpixel|4,328|331|0.360|1.269|
|cam3 · AprilGrid|Module fit|4,448|328|0.553|1.401|
|imu4 · AprilGrid|Raw|7,231|707|1.567|32.217|
|imu4 · AprilGrid|Subpixel|5,064|631|0.380|16.104|
|imu4 · AprilGrid|Module fit|5,175|628|0.462|0.928|
|imu4 · AprilGrid|Module fit or raw|7,231|707|0.574|31.618|
|imu4 · AprilTag, gain|Raw|23,870|879|2.702|4.996|
|imu4 · AprilTag, gain|Subpixel|23,199|879|1.506|5.265|
|imu4 · AprilTag, gain|Module fit|23,801|879|1.937|4.089|

[All combinations](../lab/results/GB-001/scores.csv) · [Same tags](../lab/results/GB-001/matched.csv) · [Individual reconstructions](../lab/results/GB-001/geometry.csv.gz) · [Calibration and round trip](../lab/results/GB-001/grid_rays.py). Subpixel applies OpenCV with Kalibr's corner parameters and a complete-square acceptance rule. Module fit adapts [[Open shutter]] to the two-cell border. The fallback restores both original views after any failed fit. For OpenCV proposals on cam3 the module fit accepted just 19 of 3,774 pairs. Its P95 of 1.825 mm alone would be misleading.

## Compare like with like

- On the fast set, AprilGrid plus module fit retained 5,175 pairs. Restricting the original detector to exactly these pairs gives 0.850 mm median before refinement and 0.462 mm after. The per-frame mean decreased in 554 of 628 frames. Restoring the other candidates increased tag P95 from 0.928 to 31.618 mm.
- On the slow set, the corresponding medians were 0.341 and 0.553 mm. Epipolar residual improved from 0.363 to 0.256 mrad. Better ray agreement can accompany worse scale. Equal weighting of frames also differs from equal weighting of tags. The frame mean improved in 196 of 328 images.
- On the fast set, high-gain AprilTag gave a lower side error after the module fit in all 879 frame means, while median epipolar deviation over those pairs increased slightly from 0.560 to 0.573 mrad. A low geometric residual alone does not rank the readers consistently.

For a dense calibration grid keep the guarded specialist output and the higher-coverage reader available for a joint calibration test. Transporting these values to two small moving objects would require different lenses, angles, range, readout and target validation. [[Camera service]] tests the concurrent imaging task separately.

*Reconstruction from Schubert et al., [TUM VI](https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are new measurements of the released images.*

[[Blur at the wall#Three counterexamples|On the same matched squares]], one fitted width changes scale much more on imu4 than cam3.
