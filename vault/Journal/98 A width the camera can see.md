*98  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Let the image estimate its own width

A 1.10 px blur broke the physical ray criterion in [[Concurrent cameras]]. The previous module model had an effective standard deviation of 0.68 px. Changing that constant to the renderer value would give the receiver a label it cannot have. [Plan](../lab/experiments/markers/width.md). Estimate one width or two, indexed by the printed axes, together with the inverse warp. Keep both the original solver and a full-derivative, fixed-width control. The latter isolates the Jacobian change.

For one dimension, write the black fraction in a cell as $F=\Phi(z_l)-\Phi(z_r)$ with $z_i=(x-e_i)/w$. Then

$$
\partial_{\log w}F=z_r\phi(z_r)-z_l\phi(z_l).
$$

The tangent of the inverse projection also changes with the pose. The [new normal system](../lab/history/development/98a-sigma.patch) includes that derivative. Initial width 0.68 px. Each step changes the log-width by at most 0.35. The interval 0.35–2.5 px defines the allowed solution. Record a separate flag at a bound or above an RMS of 24 grey levels. Keep failures in the comparison.

### A surprising scale error

[First numerical test](../lab/history/development/98a-sigma.log). Across 18,000 sample positions the maximum derivative discrepancy was below $3.83\times10^{-9}$. An ideal inclined tag still missed the width check. Its vertex error was only 0.00122 px, yet a generated 0.50 px was fitted as 0.50853 px. The synthetic forward model had used the tangent at the local origin. The fit uses the mean of the four initial projections. Under a homography those pixels have different scales.

[Carry the tangent through the coordinate change](../lab/history/development/98b-tangent.patch) and generate a second test directly in the estimator frame. Both passed the original 0.006 px width tolerance. [Output](../lab/history/development/98b-tangent.log). The worst corrected difference in the first group was below 0.00162 px. A fitted width is a local effective parameter.

### No universal winner

[Alternate the order](../lab/history/development/98c-field.patch) · [Probe](../lab/history/development/98c-field.log) · [Full trials](../lab/history/development/98d-two-widths.log). Timers include dispatch and complete stereo processing. The solver order rotates and reverses every four pairs. The three geometric conditions at capture are those in [[Camera service]].

|Joint successes / 400|Original|Full derivative, locked|One width|Two widths|
|---|---:|---:|---:|---:|
|Variable lighting|302|302|310|306|
|Defocused|117|62|131|131|
|8 ms exposure|160|135|150|146|
|Offset camera|270|273|268|267|
|New motion and images|180|149|173|172|

[Original image digests](../lab/results/YA-001/images.csv) · [Per-device outcomes](../lab/results/YA-001/counts.csv) · [Fitted parameters](../lab/results/YA-001/corners.csv.gz) · [Service](../lab/results/YA-001/cost.csv). Median fitted width rose from 0.635 to 1.133 px under defocus, while the median intensity residual *fell* from 9.55 to 8.50 grey levels. The residual veto removed no defocused stereo solutions for the single-width model. Even a plausible grey match can produce a poor wall angle.

[Separate challenge](../lab/results/YA-002/setup.json) · [Scores](../lab/results/YA-002/counts.csv). Shift 61 ticks, seed 928637, noise SD 9, blur 0.88 px, 2.5 ms exposure. Same motion law at a different phase. The original solution won the aggregate count here. Width estimation remains a candidate pending the receiver and real-board tests.

```bash
bash experiments/markers/focus.sh
python experiments/markers/focus.py
python experiments/markers/adapt_bench.py XR-001 XB-001 YA-repeat
python experiments/markers/adapt_bench.py XR-001 XB-001 YA-test --holdout
```

[Receiver change](../lab/history/development/98e-pipeline.patch) · [Six policy probe](../lab/history/development/98e-pipeline.log). For [[Square size]] some real patches exceed 72 px. [Changing the crop](../lab/history/development/98h-real.patch) exposed an [integer type mismatch](../lab/history/development/98h-real.log) at the C interface. [Correct the pointer arithmetic](../lab/history/development/98i-crop.patch) · [Real-image probe](../lab/history/development/98i-crop.log). Preserve exactly the board patch used in the previous reader.
