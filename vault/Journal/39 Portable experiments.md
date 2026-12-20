*39  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a compact implementation survive a change of tools?

The [baseline check](../lab/history/development/39-publication-base.log) identified the same source revision as [[Source record]] and a separate Pages revision. The following work took place in a [clean publication worktree](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664). This entry concerns local experiments. The [edit index](../lab/history/development/publication.tsv) records each publication stage, independently of the laboratory pipeline.

## A spring without a physics dependency

[[Eight image points]] depends on MuJoCo, OpenCV and a fitted camera survey. The slide and yaw oscillators are independent. With $a=c/(2m)$ and $b=\sqrt{k/m-a^2}$, the displacement from rest is

$$x(t)=x_\infty[1-e^{-at}(\cos bt+(a/b)\sin bt)].$$

Use inertia in place of mass for the yaw spring. The full 1 ms table agreed within $5.1\cdot10^{-11}$ m and $9.6\cdot10^{-12}$ rad, including CSV rounding. [Regenerate the model](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/camera_setup.py) only when changing the board or survey. [The check](../lab/history/development/39a-board.log) reproduced all nine fitted rotations, origins and both lens arrays.

The [first attempt](../lab/history/development/39b-projection.log) passed a 601-vector to the single-axis SciPy constructor. The pinned version requires [a column](../lab/history/development/39c-yaw-vector.patch). [Use analytic projection and derivatives](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/sight.py), compare 120 numbers and 120 counts against the multiview fit, then [record P95 and peak separately](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/sight.csv).

## Two archives, two forms of covariance

- [Thirty centred positions](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/returns.csv) from [[Stationary returns]] and [[Paired returns]] are CC BY 4.0 adaptations. [The importer](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/returns.py) verifies each selected member, never executes archived software and separates the two protocols. [Archive run](../lab/history/development/39d-archive-returns.log).
- [The existing covariance filter](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/budgets.py) and independent [[Square root ESKF]] agree over 640 matched trials. The new schedule preserves even the exact 50 surviving noise samples, moving just one stream to the first second. [The log](../lab/history/development/39e-pose-schedules.log) gives **37 → 64** complete tip passes in 64 paired draws. See [[When to publish a pose]].
- [Geometric cases](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/boundaries.py) include [[Two motions]], [[Correlated faults]], [[Closure test]] and [[Dependent estimates]]. The [first cross-check](../lab/history/development/39g-concordance.log) caught a difference of $3.155\cdot10^{-6}$ mm. One routine interpolated Euclidean distances, the other squared distances before taking a square root. [Keep both statistics](../lab/history/development/39h-quantile.patch) and compare equal definitions. [Final numerical cross-check](../lab/history/development/39i-defined-statistic.log) · [code](../lab/tools/compare_release.py) · [metrics and fingerprints](../lab/results/comparison/new-chapters.json).

```bash
export OT_RUN=dev
. tools/env.sh
(
  cd publication/work
  unset PYTHONPATH
  for module in sight returns budgets boundaries
  do "$LAB/.repro/bin/python" "docs/$module.py" || exit 1
  done
)
python tools/compare_release.py
```

**Next.** Show the same measurements in interactive and print form, with the time withheld next to every conditional error.
