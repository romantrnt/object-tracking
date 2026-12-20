*33  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Will the tag warn us before it is wrong?

**Question.** [[32 Opposite turns]] establishes a structural ambiguity. Before varying the simulated [[UWB]] bias, check whether a hardware quality flag can already protect position. Use a published fixed point. A solution aligned to its own mean would erase the very offset at issue.

**Acquisition.** [Zenodo 5996710](https://doi.org/10.5281/zenodo.5996710), v2.0, CC BY 4.0. The combined route did not deliver a ZIP. The [file reader](../lab/history/development/33-cttc-archive.patch) checked each of the 64 individual files against its declared size and checksum. [Acquisition log](../lab/history/development/33-cttc-archive.log) · [Source directory](https://doi.org/10.5281/zenodo.5996710). No device code ran. The [first highlight check](../lab/history/development/33b-radio-sources.log) rejected a line split across text runs. Requiring neighbouring boxes on the same line [repaired the annotation](../lab/history/development/33c-adjacent-glyphs.patch) while preserving the originals in [[Sources]].

```sh
export OT_RUN=dev
. tools/env.sh
python src/cttc.py
python src/radio_control.py
python src/radio_plot.py
python tools/workbooks.py 00 20
```

**Failure and repair.** The [first parser](../lab/history/development/33d-position-rows.patch) [stopped](../lab/history/development/33d-position-rows.log) on a missing score. Three enabled events have coordinates without a score. The [revision](../lab/history/development/33e-unknown-quality.patch) retains them and excludes them only from score comparisons. [Output](../lab/history/development/33e-unknown-quality.log). No random draws enter this comparison.

**Control.** A [second reader](../lab/history/development/33f-radio-control.patch) uses UnRAR, CSV and independent time keys instead of 7-Zip and neighbour boundaries. It verified [95,915 events](../lab/history/development/33f-radio-control.log). A case-sensitive filename expression in the [notebook](../lab/history/development/33g-radio-workbook.log) initially missed `Scenario`. The [corrected expression](../lab/history/development/33h-radio-names.patch) passed the [clean-kernel check](../lab/history/development/33h-radio-names.log). [20-Radio](../lab/notebooks/20-Radio.ipynb).

**Outcome.** A4 emitted 495 of 6,587 coordinates. All 19,465 high scores in the dataset miss 20 mm even in XY. The two high-score setups behave differently at 100 mm. [[Radio quality]] gives the geometry, figures and a comparison with the online ObjectTrack results. Keep scores and timestamps for validation. Do not grant a drawing permission from score alone.

**Next.** Compare placement changes after optical loss using an independent instrument and then test clustered range errors.
