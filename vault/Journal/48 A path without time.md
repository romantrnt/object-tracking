*48  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is an accurate trace sufficient for a live cursor?

The measured performance in the tabletop phase study appears much tighter than the ordinary ranges in [[UWB]]. First establish what was observed and which kinds of error the metric can see. Test a trivial transformation of the stored result before changing the estimator.

## Paper and implementation

Read the [14-page paper](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf). A two-line search initially selected disjoint boxes on [page 10](../lab/history/development/48a-phase-paper.log). Narrow the [anchors](../lab/history/development/48b-phase-marks.patch) to one line and check [twelve highlights](../lab/history/development/48b-phase-marks.log), including the [occlusion test](../lab/reading/UTrack3D-MobiSys24.md#page-11). The PRE and JIT numbers in `6.2.6 conflict with the ordering implied by the prose. No ranking was taken from that passage.

Follow the data release in [[Sources]]. Its [metadata](https://zenodo.org/records/11496545) gives a separate licence. Validate the 9,194,830-byte ZIP against the published checksum. SHA-256 and every selected input hash are in the [staging record](../lab/results/channel/test2.json). The source archive is unchanged. The tracker and MATLAB score files match the public Git blobs at `d3e36b5`.

```bash
export OT_RUN=dev
. tools/env.sh
python src/channel.py
python -m pytest -q -p no:cacheprovider tests/test_shape.py
python src/shape.py
python src/path_plot.py
python src/path_view.py
python tools/workbooks.py 00 27
python tools/install_books.py
node tools/jupyter.cjs 27-Order
bash tools/view-rerun.sh order
```

## Keep the reference outside the estimator

The [staging script](../lab/history/development/48c-phase-blind.patch) copies only reviewed source and the requested channels into a temporary directory. The three blind replays do not include `gt.csv`. Start at the supplied manual $(0.74,0.17,0)$ m and keep the path crops for scoring. No random draw enters the selected peak and solver path. The archive names Python 3.7, NumPy 1.21.6 and SciPy 1.7.1. The installed scientific environment is newer.

- [Test 1](../lab/history/runs/dev/channel/test1.log), [test 2](../lab/history/runs/dev/channel/test2.log), [test 3](../lab/history/runs/dev/channel/test3.log) · 904, 2,070 and 1,405 estimates, respectively. Including the optical data in a [fourth run](../lab/history/runs/dev/channel/test2-with-reference.log) leaves every estimate identical to the second. This control cannot establish the exact conditions of other releases.
- [The stored output differs](../lab/results/channel/replay.json) from test 2 by 0.0143 mm P95 and **2.0455 mm maximum**. Retain both. The cause of the maximum is unresolved. The [run record](../lab/history/development/48c-phase-blind.log) also compares phase.
- Rebuild the [grid search](../lab/history/development/48d-phase-score.patch) and directed distance computation with a KD tree. All 1,664 errors stored in `tmp.mat` match within $10^{-10}$ m. The paper describes two examples. The [replays](../lab/history/development/48d-phase-score.log) yield 17.72, 14.62 and 6.40 mm P90 under the released shape score. Do not claim that the paper's examples were identified.

## The order control

[Freeze the original spatial frame](../lab/history/development/48e-phase-clock.patch) and reverse just the estimated positions. The stored example's path score stays at 14.63 mm P90. At identical elapsed times from the two supplied crop starts, the paired P90 moves from 16.35 to 340.15 mm. The two [tests](../lab/history/development/48e-phase-clock.log) recover a known rotation and offset, and verify that perturbing the suffix cannot move the early fit. [[Path order]] compares the fits and the effect of a 100 ms delay.

[Figures](../lab/history/development/48f-phase-plates.patch) · [3D recording](../lab/history/development/48g-path-view.patch) · [Viewer check](../lab/results/rerun/order.verify.txt) · [exhaustive notebook calculation](../lab/history/development/48h-path-book.patch) · [fresh kernel and JupyterLab](../lab/history/development/48h-path-book.log). See [[Instrument gallery|screens 21 and 22]]. Next, inspect the first phase observation after a gap. A predicted increment and the measured change from the last usable peak can cover the same motion.
