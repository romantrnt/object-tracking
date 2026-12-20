*40  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the rendered experiment agree with its inputs?

The [first ten interactive plates](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/web/evidence.js) carry [[Two motions]], [[Surface geometry]], [[Eight image points]], [[Stationary returns]], [[Runtime pose]], [[Dependent estimates]], [[Correlated faults]], [[Closure test]], [[Sensor diversity]] and [[When to publish a pose]] into a single document. [Source text](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/boundaries.txt) supplies three translations and the questions for the print edition. A [small Python module](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/evidence.py) packs the recorded experiments alongside direct geometric calculations. This is a local browser test. Publication and live delivery require separate checks.

## One clock, six packets

I first placed six examples directly in the browser. That left the source link pointing at code without a pose rule. I [moved the examples into the Python calculation](../lab/history/development/40e-policy.patch). A qualified raw observation captured at 95 ms, delivered at 100 ms, is eligible through 125 ms. In contrast, a pose requested for 120 ms has no independently verified optical age.

The six cases now span [306 decisions](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/pose-policy.csv). The [independent policy](../lab/src/opaque.py) agreed on every update flag at all 51 deadlines. These flags define admission to a filter. The error checks for a visible stroke are separate. [Comparison](../lab/history/development/40f-policy-check.log).

## A narrow column

[The first pass](../lab/history/development/40d-interactive-probe.log) failed at 390 CSS pixels. Two selected Chinese buttons enlarged their containing rows by 2 px. Inspecting each descendant isolated the active button transform. Reducing just that scale in the new plates preserves the original underline. [Before](../lab/history/publication/audit/first/zh-390-twins.png) · [after](../lab/history/publication/audit/corrected/zh-390-twins.png).

The [test](../lab/history/tools/site.cjs.txt) opens a fresh local build in installed Chromium with the network off. It steps the original WASM calculation from 4.098 to 4.118 s, changes ten controls, checks PDF page targets, switches languages and downloads 6,001 data rows on desktop. [All six profiles](../lab/history/publication/audit/corrected/inspection.json) passed in widths 320–1,400 px. This verifies interactive behaviour. It does not verify the PDF files themselves.

```bash
export OT_RUN=dev
. tools/env.sh
python tools/compare_release.py
node tools/site.cjs corrected
```

**Next.** Retain the room-to-object design. Compare the value of one additional local attitude measurement when the room loses sight of the object.
