*46  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Which part of the pose must the instrument supply?

A room ray consumes a tip and a **signed** direction. A three-axis orientation also describes what happens to a switch, an asymmetric footprint or an offset emitter. Test when these distinguishable outputs can be decoupled.

**Evidence**   ·   Read the [author copy](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf) and placed [ten annotations](../lab/reading/AuraRing-2019.md) on assumptions that matter for a new use. See the [index and hash](../lab/provenance/reading-index.json) and [run log](../lab/history/development/46a-axis-reading.log). A single axis leaves roll invisible. A free object can also point either way if only channel magnitudes survive. A constrained finger is a different problem. See [[Sources]] for reported conditions.

## Build and test

Compare the exact circle for a wall normal to the object axis with a full plane intersection. Hold the pivot still. Sweep 0–360° in 0.5° steps, including the duplicated endpoint for plotting. Use five assemblies, nine viewing conditions and an independent field calculation. Deterministic geometry uses no random seed.

```bash
export OT_RUN=dev
. tools/env.sh
python -m pytest -q tests/test_axial.py
python src/axial.py
python src/axial_plot.py
python tools/workbooks.py 26
python tools/install_books.py
node tools/jupyter.cjs 25-Block 26-Axis
```

- The [first test](../lab/history/development/46b-roll-null.log) rejected the batch shape of the Euler input. [Initial code](../lab/history/development/46b-roll-null.patch) · [change to rotation vectors](../lab/history/development/46c-roll-batch.patch) · [both tests passed](../lab/history/development/46c-roll-batch.log). Keep the invalid rays. Clipping to the wall would fabricate a hit.
- Of [32,445 rows](../lab/results/axis/roll.csv), 21,014 intersect the rectangle. Only 19,467 have a valid zero-roll counterpart. At 5 m a 0.30° cant gives 50.48 mm opposite-point separation. Adding a 12 mm radial offset gives 74.48 mm. A centred, coaxial assembly gives zero. These are distances between hypotheses, with no assumed roll distribution. [[Axial roll]] derives the radius and compares it to [[Two motions]].
- [Field channels](../lab/results/axis/channels.csv) retained six local directions for two labelled dipoles even when rectification hid a half turn. Local rank cannot test this discrete symmetry. [Figure and workbook](../lab/history/development/46d-axial-plot.patch) · [execution](../lab/history/development/46d-axial-plot.log).

## Verify the reader's path

The [first interface run](../lab/history/development/46e-axis-session.log) completed, but an indented Markdown block showed the equation as code. Applied [indent removal](../lab/history/development/46f-display-math.patch) to the common builder and executed books 23–26. A [second failure](../lab/history/development/46f-display-math.log) came from restored tabs in the default workspace. [Name each test workspace](../lab/history/development/46g-named-workspaces.patch) and repeat [both sessions](../lab/history/development/46g-named-workspaces.log). Inspected the rendered equation and plot in [[Instrument gallery|screen 20]]. Next, expose the alignment control alongside the wall incidence experiment and verify its numbers independently.
