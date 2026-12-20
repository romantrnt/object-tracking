*44  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# The two medians

**Question.** Does a change of medium change the statistic? A curve of the median at each time can hide different peak times in different trials. A table of median maxima answers a different question.

$$
m(t) = \operatorname{median}_i\,e_i(t),\qquad
M = \operatorname{median}_i \max_{t} e_i(t).
$$

A reader comparing [[43 Which reference survives]] should see trajectories in the browser and per-run maxima on paper. The two summaries need not match. The paired difference uses a third ordering, taking the difference within each trial before taking a median.

**Production.** The [new vector plates](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/proof_plates.py) share the report’s native typesetting. A Chinese font extension preserves the original 1,052 glyph outlines and metrics, adds 25 characters and retains the [OFL terms](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/fonts/NotoSerifSC-OFL.txt). [Rebuild tool](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/subset.py) checks the source hash. No network font is required. Keep the original axes and colours, open a gap for the 5 m label and mark the unequal scales on the two-ray sketch.

**Failures.** The first attempt lacked [generated inputs](../lab/history/development/44c-typeset.log). Ran `node docs/experiment.mjs` and `node docs/trials.mjs` in the publication worktree. Russian intros exceeded three lines on [69](../lab/history/development/44d-print-inputs.log) and, after clarifying the statistic, [68](../lab/history/development/44h-distinct-medians.log). Shortened the leads and kept type size. A [reader check](../lab/history/development/44f-raster-audit.log) expected zero-based direct page targets. MuPDF also reports one-based page strings for explicit Fit links. [Fix the parser](../lab/history/development/44g-fit-targets.patch). A manual pass caught the erroneous curve description over a printed table. [Labels](../lab/history/development/44h-distinct-medians.patch) and [final paragraph](../lab/history/development/44i-paired-label.patch).

**Verification.** Render each language with `python docs/report.py EN`, `RU` and `ZH`, then `python docs/gallery.py` and `python build.py`. From the lab run `"$LAB/.repro/bin/python" tools/print_review.py paired` and `node tools/site.cjs paired`. [Checks](../lab/history/development/44i-paired-label.log) · [page and link audit](../lab/history/publication/audit/print-paired/report.json) · [browser log](../lab/history/publication/audit/paired/inspection.json). Each PDF has 69 pages and 282 links. Images of pages 1 and 3–56 match the pinned raster at one pixel per point. Page 2 now reaches 57 and 67. No word-box, margin or link collisions detected in the revised pages. Inspected all thirteen new diagrams in representative languages and checked the [Chinese contents](../lab/history/publication/audit/print-paired/ZH-02.png), [English construction](../lab/history/publication/audit/print-paired/EN-57.png), [Russian table](../lab/history/publication/audit/print-paired/RU-68.png) and [time curves](../lab/history/publication/audit/paired/ru-1280-bridge.png).

**Next.** Complete the linked method and licensing notes before checking the published destinations. This is a local build.
