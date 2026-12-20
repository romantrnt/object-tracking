*18  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a small fit residual certify a good calibration?

A yaw-only fixture has a hidden direction. I built [a three-axis cradle](../lab/results/mujoco/cradle.xml) with three orthogonal joints, passive torsional springs, damping and a brass-marked counterweight. Its tip is at the common centre of rotation. The nominal tracker site has a deliberate 3.2, 179.0, 1.7 mm vector to the working tip so a calibration must recover all components.

```sh
python src/gimbal.py
node tools/studio.cjs cradle
```

The [integration](../lab/results/mujoco/cradle.csv) retained the fixed tip through 10,001 states. Total energy decreased 0.3334 J. The maximum interior acceleration discrepancy was $2.16\times10^{-5}$ m/s². The real Studio capture is in [[Instrument gallery]]. This is an ideal constrained mechanism with contacts disabled.

For 96 paired draws, seed 23430, I fitted the tip with 400 poses and evaluated it on 601 different ideal orientations from the cradle. In the single-axis control, noise turns an exact rank-two centred problem into apparent rank three. Its median training RMS looks as good as the full fixture's, about 0.78 mm. The median per-trial held-out P95 is **11.12 mm** for yaw, **2.45 mm** for narrow rotations and **0.060 mm** for full travel. These are calibration errors with noisy training and ideal test poses. They exclude real assembly, thermal and reference errors.

[Source change](../lab/history/development/18-gimbal.patch) · [Build and Studio log](../lab/history/development/18-gimbal.log) · [Dynamics](../lab/results/mujoco/cradle.json) · [Inputs](../lab/results/calibration/pivot.npz) · [Trials](../lab/results/calibration/pivot-trials.csv) · [[IMU]] · [[Frames and units]]

**Next.** Verify the pivot solve with an uncentred linear system in Octave. Fit clock skew, sensor axes and radio offsets on different observations than those used to score them.
