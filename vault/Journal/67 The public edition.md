*67  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Which version reached a reader?

**Question.** Can the same files be traced from a new worktree to a downloaded report and an interactive browser session? The independent runs stay pinned to [[Source record]]. [[66 Twelve outputs from raw files]] describes the upstream measurements and the release checks.

**Local comparison.** [Six tables](../lab/history/development/67a-delta.log) differed only by round-off. The largest absolute difference was $1.854\times10^{-11}$ rounded upward. Keep the earlier bytes, rebuild the HTML, inspect all three documents and test the controls again. [Build log](../lab/history/development/67b-candidate.log) · [source inventory](../lab/history/publication/audit/67d-index/audit.json) · [distribution inventory](../lab/history/publication/audit/67e-pages/audit.json).

The distribution tree lacks the source tree’s PDF binary rule. A text whitespace test consequently flagged PDF cross-reference padding. Applying the existing attributes for that check and comparing the blobs left all four exported files unchanged. A first log command resolved its output directory relative to the wrong worktree. The corrected check below recorded the deployment from the laboratory root.

| Boundary | Evidence |
|---|---|
| Source | [a1b4f0b](https://github.com/romantrnt/object-tracking/commit/a1b4f0b02a072add1b7d21f3f60de26fedce2664) advances 5e98fcf, 125 files changed. |
| Pages | [9e1bed1](https://github.com/romantrnt/object-tracking/commit/9e1bed160d3531ee0dc829e8a3d7aefe21d76568) advances 622a68d. The four blobs match `dist`. [Remote branches](../lab/history/development/67g-remote.tsv) |
| Build | [Pages status](../lab/history/development/67h-build.tsv) reports built at 09:41:21 UTC on 20 December. |
| Download | [Direct URLs](../lab/history/development/67i-public.log) returned HTTP 200 for HTML and three PDFs. Both ordinary and versioned downloads matched the [four local SHA-256 values](../lab/history/development/67f-pages.sha256). |
| Reader | [Live test](../lab/history/publication/audit/live/inspection.json) · [post-download PDF inspection](../lab/history/publication/audit/print-live/report.json) · [test log](../lab/history/development/67h-live.log) |

Chromium 159 exercised the twenty comparisons at 320, 360, 390, 1280, 1320 and 1400 CSS pixels across the three languages. See the [dark desktop replay](../lab/history/publication/audit/live/ru-1280-reentry.png), [small-screen radio comparison](../lab/history/publication/audit/live/zh-390-prism.png) and [two rotations](../lab/history/publication/audit/live/en-1320-twins.png). Run `node tools/site.cjs live 9e1bed160d` after sourcing `tools/env.sh`. The query asks caches for a fresh response. Only the file checksums identify this edition.

**Next.** [[Public edition]] maps the pages to the laboratory tests. Reopen the confirmation and wavelength calculations from the records. Successful delivery says nothing about the accuracy of a physical device.
