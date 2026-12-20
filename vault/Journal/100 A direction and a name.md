*100  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Which information is absent from the packet?

[Primary texts and annotations](../lab/history/development/99a-directions.patch) · [Verification](../lab/history/development/99a-directions.log). The apparent counterexample to the single-tag argument in [[Room and rays]] is an active multi-antenna Wi-Fi receiver. The complete system uses extra path geometry and a trajectory prior. Test its direct term separately. Keep the passive gesture case separate again.

[Equations, solver and fixtures](../lab/history/development/100a-directions.patch) · [Run](../lab/history/development/100a-directions.log) · [Configuration](../lab/results/BR-001/setup.json) · [Manifest](../lab/results/BR-001/manifest.json).

```bash
python experiments/paired/directions.py BR-repeat
OT_RUN=PL-bearings python experiments/paired/bearing_plate.py BR-repeat
```

- **Absolute.** At the same centre, ±1° about a vertical radio direction separates the hits by 174.55 mm. One bearing gives an arbitrary minimum-angle completion. With a second, a proper-rotation SVD agreed with SciPy to within $1.47\times10^{-15}$ in Frobenius norm on the checked subset. See [[Two directions]] and [all angle tests](../lab/results/BR-001/bearings.csv).
- **Relative.** A square of antenna offsets has local rank six only for sufficiently rich path differences in this comparison. Centre, line and level-path controls fail. Analytic derivatives were checked against central differences. [Sensitivity](../lab/results/BR-001/phase.csv).
- **Identity.** Perfect unnamed length and rate tuples and two named inertial histories admit two simultaneous assignments. The points are physically separated. [Paths](../lab/results/BR-001/anonymous-traces.csv.gz) · [[Anonymous motion]].
- **Check an unexpected result.** With transverse acceleration the erroneous tilt is around the room beam direction only at zero heading in this test. The uniform ±10° yaw draw makes that tilt visible at the wall. A separate zero-noise formula and SciPy agree within $10^{-13}$ m on all 324 combinations.

[First plot run](../lab/history/development/100b-tilt.log) wrote a valid table and figure, then failed while copying a source to a directory. [Copy fix](../lab/history/development/100c-file.patch) · [Verified output](../lab/history/development/100c-file.log). The table and both figure formats were byte-identical before and after the fix. Only PL-013 is a sealed result. The three tests concern information content. A prototype must separately demonstrate path detection, antenna calibration, actual service times and device binding.
