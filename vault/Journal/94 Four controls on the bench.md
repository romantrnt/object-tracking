*94  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Can four choices be changed outside the notebook?

[[Three touches]] and [[Shaft clearance]] describe the same physical points. A four-control exercise needs a fixed comparison set regardless of the controls chosen. The design therefore reserves four positions in each block of nine. None may become a control, even when an adverse result is shown.

I considered a lookup table of 9,690 fitted outcomes. It would hide the rigid fit, the distinction between placement error and registration residual, and the distribution across the individual recordings. Instead, keep the transformed point readings. [Exporter](../lab/history/development/94a-geometry.patch) · [Derived readings and access bounds](../lab/results/TW-001/fixture.json) · [Provenance](../lab/results/TW-001/setup.json).

1. Change the local coordinates of each file by a rigid transformation. Remove the three setup points and round to eight decimals in millimetres. Keep the measured positions and nominal targets in matching order.
2. Exclude labels and filenames. Shuffle the sixty recordings within each instrument, seed **702015**. The exercise compares instruments and geometry. A recording is the unit of the fit.
3. Rank by the isotropic prediction on the nominal layout alone. Carry lower and upper tilt bounds separately from the measured tracking results. The reference [access counts](../lab/results/TR-001/robust.csv) distinguish certified and unresolved collisions.
4. Fit all 4,845 choices by the original proper-rotation SVD on both transformed datasets. Compare control RMS and held-out RMS with the [original readings](../lab/results/TG-001/sets.csv). The [largest change](../lab/history/development/94a-geometry.log) was below $1.15\times10^{-8}$ mm.

```bash
python experiments/metrology/fixture_export.py TW-repeat
```

[TW-001 manifest](../lab/results/TW-001/manifest.json). Source measurements and nominal geometry by F. Salerno, [Mendeley Data v2](https://doi.org/10.17632/jxww2xj2dr.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local transforms, ordering and collision brackets are derived here. Next compare an independent quaternion solution against these SVD scores in the browser.
