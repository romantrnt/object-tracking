*95  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Two costs of accepting a solution

The last job from [[91 Read the border]] and the receiver replay from [[93 Finding both plates]] have finished. Both start with a pose candidate. On real stereo the question is whether its geometric scale is credible. In the synthetic room the separate question is whether it arrives in time.

### A real geometric check

[AprilTag fits](../lab/history/development/91p-gain.log) · [OpenCV and AprilGrid](../lab/history/development/91n-grid.log) · [Evaluation](../lab/history/development/91r-grid.log). Projection round trip on a generated cloud was within $3\times10^{-12}$ m for a 101.087 mm baseline. I kept the proposed identities and the original fisheye calibration fixed. In [[Square size]] the leading alternative changed with the reader, and reinstating failed candidates could restore a severe tail. Picking only a favourable subset would misstate the improvement.

```bash
python experiments/markers/grid_refine.py TV-001 GV-april gain
python experiments/markers/grid_refine.py TV-001 GV-cv cv
python experiments/markers/grid_refine.py TV-001 GV-special grid
python experiments/markers/grid_scores.py TV-001 GB-repeat GV-april GV-cv GV-special
```

### A deadline in a shared room

[Receiver code](../lab/history/development/93h-chain.patch) · [Four policies first](../lab/history/development/93h-chain.log) · [All 58](../lab/history/development/93i-chain.log). Every job is charged before asking whether a visibility mask discards its detection. Compare a fixed delay, the unmodified full-search trace, the measured serial cropped trace and an ideal parallel arrangement. In the last case take the slower lens service and add both pose solves. That is a model, with no claim of actual concurrency.

```bash
python experiments/paired/image_chain.py XS-003 XS-002 XE-repeat
```

The result in [[Two hands on one clock]] narrows the earlier isolation claim. Reversing dispatch order leaves the numerical states unchanged. Giving the cameras a second visible object can make the first device miss its deadline. Even when the crossing is identifiable, more accurately measured corners have a cost. The obvious next test is a real concurrent reader with separate camera contexts, a timed end-to-end pair and a reference solver retained for numerical checks. Keep the age limit unchanged.
