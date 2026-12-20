*91  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Why is the board visible without any decoded IDs?

The public [TUM VI preprint](https://arxiv.org/abs/1804.06120) gives a synchronized stereo setup, slow camera calibration and more dynamic camera–IMU calibration. I took the 512 × 512 exports. [Plan and fetch](../lab/history/development/91a-external.patch) · [Published checksums and local SHA-256](../lab/history/development/91a-external.log) · [Ten annotations](../lab/reading/TUM-VI-2018.md) · [Reading log](../lab/history/development/91c-tum-sources.log). The grid and projection YAMLs were read directly from their ZIP archives. No pinhole approximation was substituted for the fisheye lenses.

Six inspected frames from the slow sequence contained a visible board but yielded no IDs with the ordinary print. Some high-gain frames on the fast sequence produced responses. The [configuration source](https://github.com/ethz-asl/kalibr/blob/1f60227442d25e36365ef5f72cd80b9666d73467/aslam_cv/aslam_cameras_april/include/aslam/cameras/GridCalibrationTargetAprilgrid.hpp#L31-L39) distinguishes the legacy two-cell border. I [corrected the family sampling](../lab/history/development/91b-border.patch) and retained a one-cell negative control. [Pilot log](../lab/history/development/91b-border.log) lists AprilTag counts for narrow and wide borders, OpenCV counts for the same two cases, their common wide-border IDs and the median corner mismatch. The three groups use full range, P95 and P90 white levels.

### Test the data path first

- [Local gain](../lab/history/development/91d-level.log) found at most eight registered IDs on twenty slow left images. Saturating at the 90th percentile found 98. I kept the full-range and P90 conditions and dropped local normalization.
- [Candidate readers](../lab/history/development/91e-proposals.log). OpenCV with ordinary contours returned 202 paired tags over twenty timestamps. An alternative OpenCV AprilTag contour mode returned none at full range. [Verified package](../lab/history/development/91f-specialist.log) added the native AprilGrid alternative.
- [Full pass](../lab/history/development/91g-readers.log) · [Code](../lab/history/development/91g-readers.patch) · [Manifest](../lab/results/TV-001/manifest.json). [[Printed border]] gives the outcome. Even the isolated winding check had a negative result. On a large isolated code the specialist reader got the orientation right but its median mean corner discrepancy was 12.02 px. A dense grid supplies different corner surroundings. Do not transfer that discrepancy to it.
- [First paired-patch test](../lab/history/development/91h-optical.log). Two intersecting strides left only one candidate frame per sequence, including no matched fast tags. I [removed the second stride on the probe](../lab/history/development/91i-grid.patch) and [tested all three sets of proposals](../lab/history/development/91i-grid.log). The [stereo scorer](../lab/history/development/91k-grid-test.patch) kept entire missing rows in the coverage denominator. [Pilot output](../lab/history/development/91k-grid-test.log).

```bash
python experiments/markers/tum_fetch.py
bash experiments/markers/grid.sh
python experiments/markers/grid_wheel.py
python experiments/markers/grid.py
python experiments/markers/grid_capture.py TV-replay
python experiments/markers/grid_rays.py
```

The detector alone supplies IDs to the next test. I retain both a guarded update and a fallback to the original detector. The latter can increase coverage while also passing through an inaccurate footprint. No expectation about a wall is built into the fit.

## A lost execution session

[Initial camera fit](../lab/history/development/91l-gain.log) · [OpenCV start](../lab/history/development/91m-cv-grid.log). The connection ended during refinement and the second synthetic renderer. No corresponding process survived. Six series had complete image tables and one TUM sequence had all 5,742 update rows. The incomplete OpenCV directory held no final table. I [added validation on resume](../lab/history/development/91o-resume.patch) and kept the old outputs unchanged.

[Six restored conditions](../lab/history/development/91q-room.log) were validated by reconstructing all 2,400 images and comparing their original SHA-256 values. New detector calls are needed only for the uncompleted solo conditions. [GV-004](../lab/history/development/91p-gain.log) verified input and table digests plus every expected key. [GV-005 and GV-006](../lab/history/development/91n-grid.log) use clean output folders. All three long processes now run separately from a terminal session. An incomplete log is never a result.
