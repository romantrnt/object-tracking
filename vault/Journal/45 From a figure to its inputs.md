*45  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# From a figure to its inputs

**Question.** Can the reader start from any of the thirteen added figures, identify the evidence class, find the exact inputs, and repeat the calculation without a private data directory?

**Decision.** Keep 30 derived positions from the two public CC BY 4.0 records in [returns.csv](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/returns.csv) with the transformation, attribution and hash-checked [importer](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/returns.py). Do not bundle the original archives or third-party papers. Preserve [[Stationary returns]] and [[Paired returns]] as separate analyses. No 20 mm acceptance test is silently changed into a percentile. No missing slot counts as a success in [[When to publish a pose]].

**Traceability.** [English methods](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.md) · [Russian](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.ru.md) · [Chinese](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.zh-CN.md) · [first draft](../lab/history/development/45a-methods.patch) · [entry points](../lab/history/development/45b-readers.patch) · [target checks](../lab/history/development/45c-rebuild.patch). The page and interactive destinations share a section ID. Language, PDF page, method anchor and dataset are checked together. The two archived procedures remain distinguishable from the synthetic tests in each language.

**Run.** In the publication checkout, use the reproduction environment and `sh docs/reproduce.sh`. Then run [archive import](../lab/history/development/39d-archive-returns.log), `python tools/compare_release.py` in the research environment and `node tools/site.cjs rebuilt` from the lab. Exact seeds are next to their experiments in the methods. [Full log](../lab/history/development/45c-rebuild.log) · [browser results](../lab/history/publication/audit/rebuilt/inspection.json) · [printed checks](../lab/history/publication/audit/print-rebuilt/report.json).

**Result.** Fifteen Rust tests passed. The three editions each had 69 bookmarks and 282 links. The build checked 367 distinct HTML IDs. Stationary diameters repeated to the displayed precision. No changed prior raster outside the contents page. The timestamp changes PDF file hashes between otherwise identical builds. Distinguish the eventual released bytes from independent rebuilds.

**Next.** A local build confirms targets on disk. A live test must also check the served hashes and the deployed revision. First test whether an apparently useful direction source actually measures the rotation about that direction.
