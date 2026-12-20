*Trials  /  Camera + sweep  ·  [[98 A width the camera can see]]  ·  [[99 The width after fusion]]*

# When a better image fit reaches the wall

A defocused square can give a precise but biased line of sight. Even with every optical service switched on, integrating a small error over many frames can leave a visible stroke in the wrong place. In this synthetic test a fitted blur width removes most of that error. The same change costs accuracy under motion blur.

![[width-transfer.svg]]

*The fixed-time columns give every stereo job 8 ms plus 2 ms of transport. The other columns use recorded parallel processing times plus 2 ms, rounded up to 10 ms receiver ticks. In both cases the display looks ahead another 10 ms. The time includes no real actuator, scanout or network.*

## A shared deadline

Use the two devices, masks, geometry and independent sweep pose model in [[Concurrent cameras]]. Each has 799 display instants in 8 s, repeated over 32 inertial and radio draws per image series. Rows marked **mixed** remove both optical streams for two intervals and remove OT-17 alone for a third. All counts below charge missing outputs. Correct requires a current result with centre and tip within 20 mm and the finite wall intersection within 50 mm. A new observation of one instrument cannot make its neighbour current.

|Defocus · measured camera times|Correct|Wrong|Withheld|Both correct at once|
|---|---:|---:|---:|---:|
|Clear · original|29,977|13,191|7,968|13,190|
|Clear · fitted|41,656|8|9,472|20,120|
|Mixed · original|19,686|6,554|24,896|7,379|
|Mixed · fitted|24,434|1,390|25,312|9,682|

The first three columns partition **51,136 device requests**. The final column counts **25,568 simultaneous requests** once each. The one-width solver met the 8 ms service budget on 84 of 200 defocused stereo jobs, down from 113. Each fitted job contains two independent camera reads and a shared solve. In clear view, OT-17 missed the wall criterion 8 times and OT-42 never did. All 13,191 original failures were wall misses despite both physical points passing.

After the 2 s gap ending at 3.68 s, first correct current output in the defocus test took 80 ms median and 180 ms P95 with the original fit. Both were 20 ms with the fitted width across 64 device returns. That first good tick does little to describe the following stroke. **1,388 of 1,390** residual failures across the full mixed schedule belong to OT-17. The 20 ms continuity and 7 mm uncertainty checks still let through 809 failures among 17,472 outputs. The receiver kept its original noise scale.

[Inputs and policy names](../lab/results/XE-003/setup.json) · [Counts](../lab/results/XE-003/counts.csv) · [Simultaneous success](../lab/results/XE-003/joint.csv) · [Per-return times](../lab/results/XE-003/recovery.csv) · [First draw by tick](../lab/results/XE-003/presentation.csv.gz) · [Service](../lab/results/YA-001/cost.csv)

## Three counterexamples

- **Motion.** At 8 ms exposure with measured times and full visibility, the original fit gives 37,675 correct outputs and the one-width fit gives 35,442. An isotropic blur cannot represent an arbitrary motion trail. A 3 ms inter-camera offset also survives the width fit.
- **New images.** Changing the phase, seed, exposure, noise and blur together yields 23,519 simultaneous correct ticks with the original reader and 22,557 with one fitted width. With the mixed mask the fitted reader makes 48 errors against 66 but withholds another 1,120 outputs. [Challenge](../lab/results/XE-004/counts.csv) · [Joint timing](../lab/results/XE-004/joint.csv).
- **Calibration grid.** The independent stereo check below uses measured TUM VI pixels. With a moving camera and a fixed printed target, the scale error improves on one sequence and changes little on another.

![[square-change.svg]]

For each pair of successful readers intersect valid (frame, code) keys before comparing. Compute mean absolute error of the four triangulated sides relative to 88 mm. Within a frame average the change across its matched squares, then take a median over matched frames. Positive values favour the original solver. The printed dimension is nominal. The geometry never enforces that side length.

|TUM VI|Raw pairs|Original / fitted|Common|P95 side error, mm|Median frame change, mm|
|---|---:|---:|---:|---:|---:|
|cam3|4,772|4,448 / 4,448|4,445|1.401 → 1.445|−0.002|
|imu4|7,231|5,175 / 5,183|5,166|0.924 → 0.752|−0.134|

[Full denominators](../lab/results/YG-001/scores.csv) · [Matched estimates](../lab/results/YG-001/matched.csv) · [All frame differences](../lab/results/PL-011/frames.csv) · [Block sensitivity](../lab/results/PL-011/blocks.csv). Resampling circular 30-frame blocks including missing spans gives central 95% ranges of −0.025 to +0.013 mm and −0.142 to −0.126 mm. Block lengths 10 and 60 preserve the sign pattern. These summarize within-record variability. Two records cannot establish transfer to a different lens, task or population.

D. Schubert et al., [TUM VI](https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset), IROS 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). New fits, derived errors and displays. See [[Square size]] for the optics and the rejected frames.

## Design decision

Keep the original reader as a control and the width estimate as an experimental correction. Use exposure and synchronization diagnostics before enabling that correction. A residual-only veto changed none of the fitted defocus decisions. Test whether the independent sweep and a camera disagreement can veto a bad direction without destroying useful coverage. Preserve separate device IDs even when a shared job loses its deadline.
