*66  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the compact evidence survive a fresh import?

The public tables would be of limited use if they could only be recreated with the development workspace. [[65 False certainty]] changed an inference from a phase gap, so the importer and the numerical experiment also need separate checks.

## From records to a claim

Run `bash tools/raw_validation.sh` from the [laboratory root](../lab/README.md). The [adapter change](../lab/history/development/66a-records.patch) reads versioned recording schemas. The [test](../lab/history/tools/raw_validation.sh.txt) makes a temporary copy, invokes the published importers on the UTrack3D, Wallhack, ESP32 and ESPARGOS inputs and evaluates the public analyses. All **12** compact outputs matched byte for byte in the [import log](../lab/history/development/66b-raw.log). The passive XY fit in the separate independent implementation differed by up to 0.049 mm. That is a difference between numerical solvers on the same observations. The actual human localization errors are hundreds of millimetres.

Read the [English methods](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.md), [Russian methods](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.ru.md) or [Chinese methods](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.zh-CN.md) for the data conditions and export commands. Original recordings stay outside the distribution. [[Sources]] tracks versions, reuse and the distinction between recordings and artificial interventions.

## Regression

[Methods patch](../lab/history/development/66c-methods.patch) · [rebuild](../lab/history/development/66d-rebuild.log) · [visual comparison](../lab/history/publication/audit/print-archives/report.json) · [browser checks](../lab/history/publication/audit/archives/inspection.json).

The first shell attempt at the import check failed to parse before launch. The corrected script ran independently. `sh docs/reproduce.sh` passed the Rust suite. Page 1 and pages 3–56 rasterize identically to the original in all three languages. Page 2 gains a longer contents list. Pages 57–76 expose the new comparisons. Chromium exercised 20 new sections across six language, theme and viewport combinations, including the 320 px layout and a 6,001-row export.

## What an export contains

The first asset check [expected seven inline PNGs](../lab/history/development/66e-exports.log). Two excerpts and three localized body drawings are embedded in HTML, while the PDFs use four distinct excerpts. After correcting this count, the [second pass](../lab/history/development/66f-payloads.log) detected the original font credits. The checker now requires the full license block to match the pinned digest before excluding that block from the contact check. The attribution remains intact.

[Final candidate inventory](../lab/history/publication/audit/66g-font/audit.json) · [sources for the two review sheets](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/evidence/README.md). Reviewed the contact sheets, associated links, metadata and embedded payloads. No flagged items remain at this stage. Check the staged files again after excluding harmless changes to old floating-point outputs. This is a local build.
