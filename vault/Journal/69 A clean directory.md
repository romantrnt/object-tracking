*69  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can this laboratory run without last night's results?

The [source guide](../lab/README.md) gives an entry point for another investigator. The [fixed reference](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) and [[Public edition]] must remain independently identifiable. A new empty ID tests for accidental dependencies on development leftovers.

**Before launch.** [Thirty-eight tests](../lab/history/development/69a-fixtures.log) passed with a non-existent run path. The [merged protocol](../lab/history/development/69b-protocol.patch) schedules the numerical studies, viewers and comparisons in [122 commands](../lab/history/development/69b-plan.tsv). The first local validation stopped on four Markdown paragraphs in chapters 17 and 19 which rendered literal escape sequences. [Failure](../lab/history/development/69b-protocol.log) · [fix](../lab/history/development/69c-paragraphs.patch) · [re-execution](../lab/history/development/69c-paragraphs.log). This checked 56 figures, 29 screens, 38 notebooks including the index, and 148 executed code cells in development.

**Dry run.** The [field scorer](../lab/src/evaluate.py) accepted the command for the synthetic fixture with 10 ms steps, 420 requests per group and a 2 mm illustrative margin. [Scores](../lab/history/development/69d-fixture.json) · [tool check](../lab/history/development/69d-guide.log). No physical observation has been added.

```sh
cd vault/lab
bash run.sh OT-001
```

**OT-001.** The first numerical step started at 09:48:12 UTC by the laptop clock. The [input inventory](../lab/history/runs/OT-001/inputs.json) fixes 372 file digests covering the data, catalogue and parser schemas. A catalogue entry can be present without its associated physical measurement entering the analysis. [Versions](../lab/history/runs/OT-001/environment.json) · [source snapshot](../lab/history/runs/OT-001/source) · [protocol](../lab/history/runs/OT-001/source/tools/protocol.py) · [execution ledger](../lab/history/runs/OT-001/execution.json) · [progress log](../lab/history/development/OT-001.log). The archived code is independent of edits made later.

[Initial reference check](../lab/history/runs/OT-001/logs/reference.log) confirmed the freshly built WebAssembly module against the installed laboratory and the text of three 56-page reports against the pinned repository. The [browser session](../lab/history/runs/OT-001/logs/browser.log) completed. Check remaining command exits, viewer results, numerical comparisons and file hashes before drawing any conclusion about the entire run.

## 09:52 UTC · The first integration fault

The first 27 steps passed. At step 28 Chromium measured five settings and 147 curves each, then [failed to write the record](../lab/history/runs/OT-001/logs/pad.log). The isolated run had no `output` directory. Earlier development had created it before the browser check. Keep this failed ID, including its [record of exit codes](../lab/history/runs/OT-001/execution.json), intact.

Make the [pad reader](../lab/tools/pad.cjs) create its directory after checking the run identifier and sealed status. Compare a fresh isolated result byte for byte to the earlier record. [Patch](../lab/history/development/69e-fresh-pad.patch) · [successful comparison](../lab/history/development/69e-fresh-pad.log). Also restrict the catalogue inventory to the three JSON documents the numerical programs actually read, so new literature annotations do not change a numerical input check.

Restart with `bash run.sh OT-002`. The [new ledger](../lab/results/execution.json) began its first numerical step at 09:53:49 by the laptop clock. [337 input records](../lab/results/inputs.json) · [command log](../lab/history/development/OT-002.log) · [source snapshot](../lab/provenance/OT-002.json).
