*20  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the estimator transfer to physical dynamics in simulation?

I replaced the analytic trajectory with [rail samples](../lab/results/mujoco/rail.csv) from [[11 Fixtures]]. Radio now measures nine noisy antenna distances on the carriage. The external camera poses come from [[Pixel reconstruction]] with 32 new pixel draws. Lighthouse retains its pose-level model. Sensor noise seed 100347, centroid seed 570006. The timing plan and 1.5–3.5 s gap follow [[Delayed fusion]].

## First remove sensor noise

Using the first 1 kHz sample of each 10 ms interval as the filter input produced **81.59 mm** peak tip drift over six seconds. The plain mean yielded 13.99 mm. A midpoint gave 11.43 mm. Integrating relative gyro rotation and rotating each force into the interval's initial frame before trapezoidal averaging gave 0.043 mm. All start at the true state. This test isolates numerical integration and contains no external updates.

## Now use noisy observations

The 32 trials with fitted image weights and both pose streams all pass while visible. The median peak is 0.736 mm, but mean NEES is 32.55 for a 15-dimensional error. The generic pose-noise assumption gives 210.91. A good position trace can hide a poor uncertainty model.

In the full gap, clean radio lowered the median peak from 38.10 to 29.68 mm and improved 20/32 pairs, yet the pass count fell from 7 to 3. Five previously passing draws failed. One previous failure passed. This result changes what I would optimize.

```sh
python -m pytest -q -p no:cacheprovider tests
python src/transfer.py
```

[Source change](../lab/history/development/20-transfer.patch) · [Test log](../lab/history/development/20-transfer.log) · [Noiseless traces](../lab/results/transfer/preintegration.csv) · [Sensor inputs](../lab/results/transfer/rig-sensors.npz) · [Optical fit](../lab/results/transfer/centroid-poses.npz) · [Design](../lab/history/runs/dev/transfer/setup.json) · [All trials](../lab/results/transfer/draws.csv)

**Next, fixed before testing.** On the disjoint optical calibration segment, position X and local roll have correlation −0.73 and mean roll error −0.54°. Compare diagonal RMS weights with a bias correction and a full 6 × 6 pose covariance on the same 32 trials. Keep checks for both visible operation and the gap.
