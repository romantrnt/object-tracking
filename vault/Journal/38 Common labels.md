*38  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a solver rule double as a release rule?

**Starting point.** [[Identity loss]] exchanges reconstructed labels. Test a swap earlier, at the actual image input. Preserve the [MIT solver excerpt](../lab/src/dpoint_solver.py) and keep the application outside the benchmark. [Paper pp. 5, 10, 12–14](../lab/reading/SQPnP-2020.md) distinguish back-projection cost, positive depth and the published image-error test. The local [annotation log](../lab/history/development/38c-sqpnp-criterion.log) records seven highlights.

**Observation.** [Same pixels and priors](../lab/history/development/38-prior-pose.patch) · [solver log](../lab/history/development/38-prior-pose.log) · [frames](../lab/results/pnp/frames.csv.gz). Seed 440719 generates the centroids, 671135 the pair choices. Under the screen mask, a 0.55 px post-filter removes corrupted poses, yet 326 clean misses pass. [[One camera]] gives the denominators. A clean image residual alone cannot support the release decision.

**Change.** [Pair the same four labels](../lab/history/development/38b-same-four.patch), seed 706352. [Only 103 instants](../lab/history/development/38b-same-four.log) have the required overlap behind the screen. Repeating N9 was far better than repeating N3. This narrow subset also changed the solver initialization. [Hold the estimator fixed](../lab/history/development/38d-constant-fit.patch) over all 601 frames with the same number of measurements and let each camera use its visible labels. [Results](../lab/history/development/38d-constant-fit.log) separate viewpoint, grip, survey calibration and a shared survey shift. A second viewpoint helps depth. A room translation defeats the local uncertainty test.

```bash
export OT_RUN=dev
. tools/env.sh
python src/pnp.py
python src/pnp_pair.py
python src/leverage.py
python src/pnp_plot.py
python tools/workbooks.py 00 24
```

The [two panels](../lab/history/development/38e-camera-plates.patch) and [chapter 24](../lab/notebooks/24-Depth.ipynb) expose the missing frames and verify the gauge symmetry by explicit Brown–Conrady projection. [Kernel and plot adjustment](../lab/history/development/38f-depth-check.log). [[Eight image points]] records what changes when the priors, estimator and count stay fixed.

**Next.** Make the gap between image fit and metric accuracy testable from a short standalone example. Keep the independent optical solver and camera survey separate from the public bearing model.
