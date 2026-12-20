*80  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Can a good marker fit hide an unusable wall hit?

[[Optical code budget]] resolved a difference in detection rate. It gave no attitude or depth bound. I used the [OpenCV square convention](https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html) and the [IPPE authors’ example](https://github.com/tobycollins/IPPE) to retain both planar solutions. The alternative SQPnP solver sees the same four central-camera points. A second control buys two viewpoints and fits a rigid body jointly to the outer cameras. The implementation sees only decoded IDs, calibrated cameras and corner coordinates. An ambiguous duplicate yields no pose. [[Pixel reconstruction]] · [[Identity loss]]

[First patch](../lab/history/development/80a-geometry.patch) · [failure](../lab/history/development/80a-geometry.log). The 3-exposure MI-check probe predates per-frame hashes. I [limited the exception](../lab/history/development/80b-pilot.patch) to that named probe and its three ticks, retained the full-run digest test and [executed all 648 pilot rows](../lab/history/development/80b-pilot.log). The [first partial read](../lab/history/development/80c-incomplete.log) failed on a Python local variable shadowing `all`. [Rename](../lab/history/development/80d-first.patch) · [new output](../lab/history/development/80d-first.log).

```bash
python experiments/markers/measure.py
python experiments/markers/measure.py MI-check MG-probe
python experiments/markers/measure.py MI-001 MG-first --partial
```

The [partial control](../lab/results/MG-first/layout.json) freezes only the four completed input sets at the time of execution. Its 16,800 rows are solver requests, including missed poses. The [30 ideal round trips](../lab/experiments/markers/measure.py) returned a worst wall discrepancy below 0.000001 mm. A simultaneous valid swap in both cameras preserves a near-zero reprojection error and gives the wrong device more than 400 mm of centre error for every ideal test pair. Projection is no substitute for a binding.

At 1,800 px and 1 ms with native 36h11, IPPE on OT-42 produced 196 poses on 200 frames. The median residual was only 0.04 px. Zero met the 20 mm tip target. Two cameras 2 m apart produced 192 poses, all within 20 mm at the tip, yet only two hit within 50 mm at the wall. The latter is a proposed interaction threshold. Use all 200 requests for each rate. [Scores](../lab/results/MG-first/scores.csv) · [per-request data](../lab/results/MG-first/poses.csv.gz) · [[Device identity]].

Next test whether the effect is specific to the printed symbol or to the camera model, assess a correction using only image information and hold the design fixed for the high-resolution and longer-exposure cases. The remaining MI-001 images were still being processed.
