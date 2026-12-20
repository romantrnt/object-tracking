*16  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Are pose assumptions hiding a weak direction?

[Eight labelled LEDs](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/layout.mjs) and the [[11 Fixtures|MuJoCo carriage]] supply a known body and motion. A 1920 × 1200 synthetic camera observes centroids. I used a shared lens model and separate camera orientations to isolate the cost of the screen. A camera-specific unknown lens and blurred imagery remain outside this experiment.

## Calibration needed another pass

The [first calibration](../lab/history/development/16-camera.log) stopped on the minimum control count. A room-wide sample put only about 4% of points in the downward camera's useful field. I kept 340 room samples, added 160 central points, then withheld every fourth one. The [second run](../lab/history/development/16b-survey.log) held out 41 usable points for N9. Its RMS reprojection error was 0.362 px, the largest of nine. The 26 board views fit at 0.163 px RMS. Calibration and test points have different perturbations.

```sh
python src/camera.py
```

Seed 440719. Screen visibility, direction cosine >0.05, and the image boundary determine the available pixels. At least two rays are required per reconstructed LED, followed by rigid registration on at least three well-spread labels.

| Condition | Valid / 601 | Tip P95 | Wall P95 |
|---|---:|---:|---:|
| Open | 601 | 0.94 mm | 20.33 mm |
| Screen | 601 | 3.21 mm | 67.49 mm |
| Screen and grip | 601 | 4.00 mm | 78.28 mm |
| Screen and wrap | 0 | undefined | undefined |

**Unexpected cost.** A deliberate 1 s exchange of the two most distant visible labels produced 100 gross tip failures and 100 missing wall hits. Rejecting shapes with residual RMS above 3 mm suppressed all 100 and another **55 clean frames**. I count all 155 missing poses as continuity failures. The 30 mm common survey shift failed all 601 frames while the fitted shape residual stayed the same.

[Initial code](../lab/history/development/16-camera.patch) · [Survey change](../lab/history/development/16b-survey.patch) · [Control points](../lab/results/camera/calibration.npz) · [Pixels](../lab/results/camera/centroids.npz) · [Pose arrays](../lab/results/camera/poses.npz) · [Per frame](../lab/results/camera/frames.csv) · [Totals](../lab/results/camera/summary.csv) · [[IR cameras]]

**Next.** Fit a rigid body directly to pixels, preserving single-ray observations. For identity, compare a search over one label exchange against the hard shape gate, then test random exchanges and two simultaneous swaps on fresh noise.
