*32  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can an ideal tag solve the blackout?

**Question.** [[31 Pose reports]] showed a statistical trap. Could perfect ranges escape the geometry problem even with no runtime involved? Start from the static rotation in [[Room and rays]]. Put the moving pivot at the tag. Opposite turn rates with opposite gyro offsets leave the same body-frame centripetal term. A centred single-tag shortcut would hide the initial velocity condition.

**Build.** [Closed form and counterbalanced fixture](../lab/history/development/32-twin-paths.patch). The first run passed one long vector of single-axis angles to SciPy and [failed](../lab/history/development/32-twin-paths.log). An explicit column [fix](../lab/history/development/32b-turn-axis.patch) restored the intended shapes. [Mechanical run and Studio log](../lab/history/development/32b-turn-axis.log).

```sh
export OT_RUN=dev
. tools/env.sh
python src/twins.py
python src/sensitivity.py
python -m pytest -q -p no:cacheprovider tests/test_twins.py
python src/ambiguity_plot.py
python tools/workbooks.py 00 17
python src/twin_view.py
bash tools/view-rerun.sh twins
```

**Evidence.** This deterministic test needs no random seed. With 0.5°/s turns, two seconds, 80 mm tag offset and 180 mm tip, the [two records](../lab/results/ambiguity/mechanical.npz) impose separate 1.396, 4.538 and 87.275 mm lower bounds on centre, tip and wall. The raw gyros differ until the stipulated biases are added. The velocities differ at entry. See [[Two motions]].

**Countercheck.** I propagated the right-error transition, then perturbed initial conditions directly with SciPy rotations. Across fifteen 2 s checks the largest scaled derivative discrepancy was $7.94\times10^{-9}$ or less. Rank rises from 11 at rest to 15 on a multi-axis path. Only six modes reach one noise unit in the latter case. See [[Window rank]], [matrix construction](../lab/history/development/32c-window.patch), [sweep output](../lab/history/development/32c-window.log) and [symbolic test](../lab/notebooks/17-Ambiguity.ipynb).

**Viewer check.** The [first recording](../lab/history/development/32d-paired-view.patch) opened near the instant when the candidate rays overlap. Changing the [playback speed](../lab/history/development/32f-entry-scenes.patch) made the split visible earlier in the viewer. Scientific timestamps are unchanged. [Notebook and figure log](../lab/history/development/32e-ambiguity-check.log) · [application verification](../lab/history/development/32f-entry-scenes.log) · [[Instrument gallery]].

**Next.** Test correlated, positive range errors separately. A strong residual check can fail when the wrong ranges agree on one displaced point.
