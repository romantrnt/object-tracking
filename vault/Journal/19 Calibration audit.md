*19  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can an independently fitted parameter survive another test?

The [first clock export](../lab/history/development/19-calibration.log) failed on a duplicate pulse column. I separated the observed pulse time from its model prediction and reran with the unchanged seed 203946. The three independent random children cover timing, sensor axes and radio surveying.

```sh
python src/calibration.py
python src/calibration_plots.py
python tools/workbooks.py 00 08
python src/rig_view.py
bash tools/view-rerun.sh cradle centroids
```

**Clock.** P95 absolute error on the final minute fell from 12.23 ms with an arrival fit to 0.071 ms with independent pulses. A later frequency change broke the frozen model. [[Clock alignment]] gives the residuals.

**Axes and offsets.** A six-setting affine fit reduced simulated gyro vector RMS from 0.02487 to 0.00262 rad/s in a moving check. Robust radio calibration on corrupted data reached 32.05 mm test RMS. The fitted site locations remained less accurate than the nominal locations. [[Sensor calibration]] explains this distinction.

**Cross-check.** The full six-parameter system in [Octave](../lab/tests/pivot.m) agrees with the centred [[Pivot fit]] within $4.3\times10^{-13}$ m for draw zero in all three conditions. The [notebook](../lab/notebooks/08-Calibration.ipynb) checks the outputs.

Two new Rerun views record the driven mechanism and the optical fits. The first writer treated 501 single-axis Euler angles as one rotation and stopped. Switching to explicit vectors fixed the shape. Both records pass validation and open. See [[Instrument gallery]].

[Implementation](../lab/history/development/19-calibration.patch) · [Naming fix](../lab/history/development/19b-clock-fields.patch) · [Results](../lab/history/development/19b-clock-fields.log) · [Viewer failure](../lab/history/development/19c-viewer.log) · [Writer](../lab/history/development/19c-viewer.patch) · [Vector correction](../lab/history/development/19d-angles.patch) · [Viewer log](../lab/history/development/19d-angles.log) · [Plot code](../lab/history/development/19e-calibration-plots.patch) · [Notebook checks](../lab/history/development/19e-calibration-plots.log)

**Next.** Route dynamic samples through the delayed estimator. This separates the implementation's integration error from the trajectory used to generate the reference tables.
