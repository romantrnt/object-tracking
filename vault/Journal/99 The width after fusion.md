*99  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Does a better camera model make the displayed ray safer?

[[98 A width the camera can see]] changed the image solver. A fit with lower pixel error could still create a persistent direction error or miss a service deadline. Keep one image sequence per condition and use the same independent noise draws. Compare on the display clock. [Camera patch](../lab/history/development/98e-pipeline.patch) · [Width solver](../lab/experiments/markers/focus.c).

```bash
python experiments/paired/image_chain.py YA-001 XE-replay --width
python experiments/paired/image_chain.py YA-002 XE-test --width
python experiments/markers/grid_width.py TV-001 GV-006 YG-check
OT_RUN=PL-repeat python experiments/markers/width_transfer.py
```

The figure command reads the archived IDs. [198 receiver policies](../lab/history/development/98f-filter.log) · [78 on the separate image series](../lab/history/development/98g-holdout.log) · [Grid](../lab/history/development/98j-actual.log) · [Checks and plots](../lab/history/development/99b-compare.patch) · [Resampling](../lab/history/development/99b-compare.log). Seed 562931 for 2,048 block draws. Original image seeds 72691 and 928637, shifts 17 and 61. The [first](../lab/results/XE-003/manifest.json) and [second](../lab/results/XE-004/manifest.json) manifests have SHA-256 prefixes `f760946ebdd9` and `6a5ca16cd6a6`.

The matched 10 ms service comparison counts 14,717 wrong current outputs with defocus, dropping to 10 with one fitted width among 48,896 issued in both. At 8 ms exposure it gets worse, 6,718 to 7,530 out of 45,888. The two-axis extension adds no improvement in the defocus comparison at matched cost. Locking the new derivative at 0.68 px gives 29,862 errors under defocus. Changing the derivative alone is harmful in that condition.

[[Blur at the wall]] tracks coverage, per-device losses, the independent image challenge and observed board scale. [First routing audit](../lab/results/XE-003/route.csv) · [Second audit](../lab/results/XE-004/route.csv). Both report zero wrong routes, reject 378 expired observations each across their plans and preserve receiver state under the tested reversed delivery orders. For all three tested readers, the two-instrument state differs from both solo streams at measured service times. Identity isolation alone does not buy time isolation.

A second question arose from [four primary readings](../lab/history/development/99a-directions.log). Can one radio direction supply the missing attitude? Separate instantaneous geometry, temporal constraints and emitter identity before assigning a weight.
