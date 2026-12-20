*21  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is correlation the missing correction?

[[20 Rail replay]] showed position X and local roll moving together. Fit a constant six-coordinate mean, subtract it in the appropriate tangent frame, then compare a diagonal factor with the Cholesky factor of the centred sample covariance. The optical training interval is 4.21–6.00 s, disjoint from the 0–4.20 s navigation trial and generated with different centroid noise.

The generalized QR update passed a [matrix-noise regression](../lab/tests/test_correlation.py) against direct covariance conditioning. Replaying the previous diagonal model reproduces all original transfer peaks and NEES values. The attempted improvement has a mixed result.

| Visible operation | Median peak | Mean NEES |
|---|---:|---:|
| Per-axis RMS | 0.736 mm | 32.55 |
| Remove mean, diagonal | 0.567 mm | 19.60 |
| Remove mean, full | 0.565 mm | 24.93 |

For the two-second radio gap the corresponding medians are 29.68, 29.83 and 30.00 mm. The training residuals are correlated, but a fixed covariance learned over a small portion of the motion is not sufficient to model every view. Keep both accuracy and consistency as separate outcomes. Test on independent motions before choosing an optical noise model.

```sh
python -m pytest -q -p no:cacheprovider tests
python src/correlation.py
python src/transfer_plates.py
python tools/workbooks.py 00 09
```

[Diff](../lab/history/development/21-correlation.patch) · [Checks](../lab/history/development/21-correlation.log) · [Moments](../lab/results/transfer/correlation.json) · [Paired draws](../lab/results/transfer/weights-draws.csv) · [Figure and book](../lab/history/development/21b-transfer-plot.patch) · [Execution](../lab/history/development/21b-transfer-plot.log) · [[Transfer test]]

**Next.** Write delivered packets to disk, strip the ideal trajectory from the replay input and validate each emitted state from a reopened file.
