*28  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can another reader reach the same evidence?

**Problem.** A list of successful commands leaves order, dependencies and output locations implicit. A subsequent replay must preserve this working run. Create a fresh-ID recipe, snapshot the sources, write a step ledger, record package versions and reject collisions. The launch script targets the installed tools without replacing their demonstration files.

~~~sh
export OT_RUN=dev
. tools/env.sh
python tools/protocol.py check
python -m pytest -q -p no:cacheprovider tests
node tools/jupyter.cjs 14-Sweeps
python tools/validate.py
node tools/entry.cjs
~~~

The initial [recipe](../lab/history/development/28-recipe.patch) rejected `dev` as intended. [Environment and command check](../lab/history/development/28-recipe.log) · [Source](../lab/history/tools/protocol.py.txt) · [Launcher](../lab/open.sh)

**Drawing review.** [First plate change](../lab/history/development/28b-diagrams.patch) drew a room at 2.70 s and the body in [[Frames and units]]. The end view lost its left edge and room labels crossed the box. The [correction](../lab/history/development/28c-labels.patch) widens the field, separates letters from lines and gives the wall ray a neutral stroke. The figure uses the stored trajectory and node coordinates. The screen is an illustrative geometry over that path. The source gap was imposed on a clock.

**Validation.** The development inventory had 16 notebooks with 60 executed code cells, 21 paired SVG/PNG figures, 13 application captures and 11 passing Python tests at this point. Across the 20 published navigation conditions, the largest discrepancy between the reported median peak and independent calculation was $3.52\times10^{-11}$ mm. This is computational parity on the shared inputs. [Checks](../lab/history/development/28d-audit.patch) · [Output](../lab/history/development/28d-audit.log) · [Point-in-time result](../lab/history/development/28-validation.json)

**Entry point failure.** [Launcher inspection](../lab/history/development/28e-open.log) verified argument construction. The [first browser probe](../lab/history/development/28f-jupyter-entry.log) opened the correct file but counted a hidden paragraph anchor as the first experiment. A [filtered locator](../lab/history/development/28g-jupyter-link.patch) found 15 actual links, clicked the first by name and opened [[04 False restart|the first recovery experiment]]. [Successful test](../lab/history/development/28g-jupyter-link.log) · [JupyterLab index](../lab/notebooks/00-Index.ipynb) · [All patches](../lab/history/development/index.tsv)

**Open question.** Earlier tests change several ingredients together. Before the clean replay, separate the amount of information from the choice of sensor. Challenge the geometry with moving cover and bound replay history.
