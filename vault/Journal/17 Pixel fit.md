*17  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Which part of the optical pipeline lost precision?

Rigid registration of independently triangulated LEDs weights a poorly intersected point like a well-constrained one. I retained that solution as the initializer and formed a second objective on the actual synthetic pixel coordinates. A central-difference test checks all six Jacobian columns. The largest discrepancy is below $4.4\times10^{-7}$ in pixel derivatives.

The first run completed the direct fit, then stopped with an SVD failure in the label repair. A candidate swapped a missing point into a valid slot. The [repair](../lab/history/development/17b-valid-pairs.patch) restricts each proposed exchange to frames where both labels exist. A [new regression test](../lab/tests/test_identity.py) exercises a different absent LED in each frame.

```sh
python -m pytest -q -p no:cacheprovider tests/test_identity.py
python src/pixels.py
python src/optical_plates.py
python tools/workbooks.py 00 07
```

**Result.** Six Gauss–Newton iterations reduced wall P95 from 67.49 to 21.16 mm behind the screen. Searching one transposition repaired the 100 imposed exchanges in [[16 LED centroids]]. With eight new centroid draws, seed 80361, six of 4,808 frames were withheld in the no-fault case and six with a single exchange. All two-pair faults were withheld. Suppression remains a loss of continuity.

[First code](../lab/history/development/17-pixel-fit.patch) · [Failure](../lab/history/development/17-pixel-fit.log) · [Recheck](../lab/history/development/17b-valid-pairs.log) · [Figures and notebook](../lab/history/development/17c-optical-plates.patch) · [Execution](../lab/history/development/17c-optical-plates.log) · [[Pixel reconstruction]] · [[Identity loss]]

**Next.** Build a calibration fixture with a second and third rotation axis. A perfect yaw hinge cannot establish the full tip offset.
