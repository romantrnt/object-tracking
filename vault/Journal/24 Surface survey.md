*24  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# What if the target is not planar?

**Question.** Can the pose be exact and the stroke still miss by over 20 mm? [[Frames and units]] defines the nominal plane. Its intersection has no way to accommodate a tilted or bowed installation.

I kept the 6,001 true rays in [[Fixed gain replay]] and changed only the target. A uniform depth correction would absorb a translation while leaving spatial errors. A mesh allows local depth variation and a nearest-surface test. I used metre coordinates and seed `24158` for 147 independent depth perturbations.

~~~sh
"$LAB/.geometry/bin/python" src/surface.py
python src/surface_plot.py
python tools/workbooks.py 00 12
~~~

[Initial implementation](../lab/history/development/24-surface.patch) · [Results](../lab/history/development/24-surface.log) · [Second change](../lab/history/development/24b-surface-figure.patch) · [Notebook log](../lab/history/development/24b-surface-figure.log)

![[panel.svg]]

*Fig. 24 · Each point on the left represents a simulated survey location. Horizontal error in the right-hand plot is the magnitude of the two wall-coordinate errors on a log scale.*

**Observation.** Against bisection, XZ P95 is 61.307 mm on the nominal plane, 0.0113 mm on an exact high-resolution mesh and 1.312 mm on the noisy survey mesh. A plane control agrees within 1.081 µm. A baffle catches 905 rays. An analytic rectangle test identifies the same set exactly. Reversed, parallel and out-of-bounds directions correctly miss.

[Survey points](../lab/results/surface/survey-points.csv) · [Per-tick residuals](../lab/results/surface/residuals.csv) · [Arrays](../lab/results/surface/hits.npz) · [Validation](../lab/results/surface/audit.json) · [Independent root check](../lab/notebooks/12-Surface.ipynb)

**Decision.** Keep target registration separate from pose tracking. [[Surface geometry]] defines the coordinates and the missing-output rule. Next check the application boundary, including what happens to an active stroke when a hit becomes invalid.
