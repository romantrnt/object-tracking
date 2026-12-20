*47  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a reader reproduce the wall circle in the browser?

**Extension**   ·   A slider for incidence and a slider for roll describe distinct rotations. Share the distance control. Keep roll in a separate view so every wall error has a defined reference. Use the pivot rather than the contact point as the origin of the angle. [[Axial roll]] gives the derivation.

## Independent implementations

1. [A keyed comparison](../lab/history/development/47a-roll-check.patch) joins on distance, offset, cant and angle with a uniqueness check. Take the 5° grid common to the [compact table](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/axial.csv) and the denser [rigid transforms](../lab/results/axis/roll.csv). Use no interpolation. This comparison is deterministic.
2. [Public equations, translations and controls](../lab/history/development/47b-axial-controls.patch) calculate the signed circle from the alignment. Across 730 matched rows the maximum absolute difference on 2,190 coordinates was below $5.1\times 10^{-9}$ in the stored units of mm or degrees. See [results](../lab/results/comparison/new-chapters.json) and [run](../lab/history/development/47b-axial-controls.log).
3. [Method edits](../lab/history/development/47c-sideways.patch) connect the half-turn separation, its minimax interpretation and the direction-sign condition to the [source](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.md#incidence). [Screen at 1280 px](../lab/history/publication/audit/rollcheck/ru-1280-roll.png) · [390 px](../lab/history/publication/audit/rollcheck/zh-390-roll.png) · [Page 58](../lab/history/publication/audit/print-rollcheck/EN-58.png). Keep the incidence plot in print. The new numerical example and the links give the roll comparison without shrinking that plot.

## Acceptance test

```bash
export OT_RUN=dev
. tools/env.sh
python tools/compare_release.py
node tools/site.cjs rollcheck
../../.repro/bin/python tools/print_review.py rollcheck
(cd publication/work && ../../../../.repro/bin/python docs/check_publication.py)
```

[Six profiles](../lab/history/publication/audit/rollcheck/inspection.json) exercise page state and controls. [All three 69-page files](../lab/history/publication/audit/print-rollcheck/report.json) retain the 55 earlier page renderings outside the contents. Each has 284 links. [376 unique site anchors](../lab/history/development/47c-sideways.log) passed. These checks cover **local** builds. A push and deployment require separate verification. Next, challenge the projected accuracy of radio on a short object.
