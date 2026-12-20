*01  /  Baseline  /  20 December 2026*    ·    [[Lab Notebook]]   ·   [[Study design]]

# Does a changed file change the result?

**Question.** Four entries in [the previous checksum list](../lab/history/verify/reproduced-sha256.txt) passed for the installed build and failed for the published `dist` files. Could a version mismatch explain a tracking discrepancy?

**Decision.** Rebuild the pinned Git archive with the installed offline toolchains. Running `docs/reproduce.sh` in place would overwrite the source results. Keep two independent comparisons, one against the checkout and one against the earlier installation.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
nice -n 10 python src/reference.py
```

**Observed.** The laptop created the [build log](../lab/history/runs/dev/reference/rebuild.log) at 02:53:51 UTC. Fifteen Rust tests passed. The fresh WebAssembly hash agrees with the previously installed one. Of 15 compared CSV/JSON files, six differ from Git at byte level. The largest absolute numerical difference was $1.86\times10^{-11}$ or less across the compared fields. The extracted layout text of all 56 pages matches for each of EN, RU and ZH. Text equivalence alone cannot prove graphic equality.

[File differences](../lab/history/runs/dev/reference/comparison.json) · [Data table](../lab/results/reference/peaks.csv) · [Git file hashes](../lab/results/reference/checkout_sha256.json) · [Adapter](../lab/src/reference.py) · [Environment](../lab/tools/env.sh)

**Interpretation.** The small numerical differences do not change the reported millimetre results. The original program reran successfully. Its output can now be used as a comparison target.

The pinned archive and the desktop copy are compared in [[Source record]]. The next control, [[02 WASM export]], tests behaviour through the browser.

**Next.** Check the actual browser CSV and build an independent causal replay. Look for a mistake that matching two binaries would miss.

[Code at checkpoint 01](../lab/history/development/01-baseline.patch) · [[Upstream chronology]]
