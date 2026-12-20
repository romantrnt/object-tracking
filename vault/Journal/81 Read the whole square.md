*81  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Recover geometry from the image, with the identity already fixed

The very small IPPE residuals in [[80 A small residual]] did not predict wall accuracy. A corner may move coherently with the other three. A subpixel line fit can also be affected by the neighbouring modules. I compared the untouched corners, a published direct edge objective, and a fit to all black and white modules. The decision remains at capture time. No inertial or future pose resolves ambiguity here.

[Frame selector](../lab/history/development/81a-pixels.patch) · [12 full-frame checks](../lab/history/development/81a-pixels.log) · [600 frame checks](../lab/history/development/MW-001.log) · [window input](../lab/results/MW-001/windows.npz). The reader selects windows from unique registered codes. The renderer must reproduce each entire image hash before cropping. The solver sees only the crop, corner guess, printed code and family. It does not read the trajectories.

For Kallwies, Forkel and Wuensche I inspected [the authors' examples](https://www.mucar3.de/icra2020-apriltags/) and the pinned [line objective](https://github.com/UniBwTAS/apriltags_tas/blob/7239eb7118bef66010659a36f913283f296b3bf9/apriltags_tas/include/apriltags_tas/edge_cost_functor.h). The package depends on ROS and Ceres. The first license query looked for a root package. The actual ROS [subdirectory](https://github.com/UniBwTAS/apriltags_tas/tree/7239eb7118bef66010659a36f913283f296b3bf9/apriltags_tas) has BSD-3-Clause terms. I ported its clipped intensity ramp and line masks to OpenCV and SciPy, fitting each unit normal by angle. This compares an objective with a different optimizer. It does not test the authors' detector or their partial-occlusion filtering.

[Direct edge change](../lab/history/development/81c-edges.patch) · [service times](../lab/history/development/81c-edges.log) · [module fit](../lab/history/development/81b-template.patch) · [gradient and blank tests](../lab/history/development/81b-template.log). The new fit estimates illumination, contrast and a homography from a blurred dictionary. The 0.68 px effective blur is informed by the synthetic lens and pixel aperture. It is a favourable prior. Fit at most seven updates. Decline an apparent half-side below 6 px or a >2 px corner correction. This last decision only controls the refined branch.

[Projection and score](../lab/history/development/81d-reproject.patch) · [first output](../lab/history/development/81d-reproject.log) · [MF-001](../lab/results/MF-001/scores.csv). Native 36h11 at 1,800 px, 1 ms. Baseline, direct edges and module fit put **45, 111 and 392** of 400 requested stereo rays inside a proposed 50 mm wall tolerance. The last fit added 5.72 ms median per candidate on the test host. Four crops per shared stereo exposure already cost about 23 ms serially before acquisition and detection. A useful geometric result still has to meet [[Presentation time]].

## Carry the controls into new conditions

[Fixed comparison](../lab/history/development/81e-transfer.patch) · [first two transfers and failure](../lab/history/development/MW-first.log). The OpenCV 4 × 4 transfer [MF-002](../lab/results/MF-002/scores.csv) also gave 392 / 400 for the module fit and zero in the original corner-only control. At 900 px [all 443 decoded candidates](../lab/results/MP-003/corners.csv) failed the minimum-size condition. The scorer required columns that could not exist in that record. I [preserved all requests with empty output](../lab/history/development/81f-all-missing.patch) and reran only the [scoring step](../lab/history/development/81f-all-missing.log). [MF-003](../lab/results/MF-003/scores.csv) now shows zero refined poses. An empty set has no conditional percentile.

```bash
bash experiments/markers/windows.sh MI-001 check1:2:1:april check2:2:1:aruco check3:1:1:april
python experiments/markers/compare.py MF-again MP-003 ME-003
```

Next challenge the same fit with a change in exposure and spatial sampling. Test calibration drift, nonuniform light, and genuinely held-out pixels before using its low errors to set [[Release rule|a release rule]].
