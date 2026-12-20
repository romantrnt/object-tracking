# Run logs, original hashes and portable paths

[Lab Notebook](../../Lab%20Notebook.md) · [Run the experiments](../README.md)

A journal entry is a record of what ran and what changed at the time. It can contain commands from an earlier environment, an earlier name or a deliberately failed run. For executable commands in this branch follow the [portable guide](../README.md). The earliest source claims are tied to the [pinned 56-page edition](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181). Later comparisons identify their own source revision. There is no reconstruction of undocumented author intent.

## From a question to a result

1. Start with [the dated entries](../../Lab%20Notebook.md) and the [topic map](../../Research%20map.md).
2. Follow the question to the source files in `development/`. The [change list](development/index.tsv), [publication changes](development/publication.tsv), [service study](development/retention.tsv), [dual study](development/paired.tsv) and [optical experiments](development/marker.tsv) identify incremental changes. A patch is historical evidence, not a patch to apply to this branch.
3. [OT-001](runs/OT-001/execution.json) records the original failed integration. [OT-002](../provenance/OT-002.json) identifies the later 122-step reconstruction, exact hashes, substitutions and omissions. [The saved execution](../results/execution.json) and [validation report](../results/validation.json) belong to the original numbered run. [This branch's portable plan](../tools/plan.tsv) runs the numerical, browser and notebook stages independently of the original application sessions.
4. Named extension runs sit beside the portable OT-002 outputs under `results/`. Each experiment records what it used. [The extension index](../provenance/extensions.json) lists their sizes and seals where available. Do not compare new wall-clock timings byte-for-byte.
5. The `src/`, `tools/` and `experiments/` directories contain the runnable versions. A `source` folder inside a result identifies a historical snapshot. Its paths and dependencies describe that experiment. Use the portable directories to rerun.

## Portability

The [original fixture patch](https://github.com/romantrnt/object-tracking/blob/bd62a004e52d2f9e13fe5d1e7745581ef6edb8fd/vault/lab/history/development/97b-exercise.patch) retains the first HTML layout. Its portable copy omits one display label. The notebook setup cells omit a repeated banner and its printed output. All numerical cells, results and original run digests remain unchanged.

The original installation contained a shallow checkout, a clean rebuild and separate numerical, graphics and geometry environments. [Build output](verify/reproduction.log) and [checksums](verify/reproduced-sha256.txt) describe the initial verification. The original working directories do not travel with this branch.

- Local paths and temporary process details have been normalized in the history. The [ledger](../provenance/history.json) records original digests, whether each included item is byte-identical and where it lives here. A repeated development artifact can link to the identical later output. An earlier notebook points to its current portable chapter. The historical launcher and installation scripts are inspection-only snapshots. Portable equivalents are in [the guide](../README.md).
- The initial installation and OT-002 rebuild agreed on the WASM digest. The executable embedded in the pinned Git page had different bytes. Both browser exports are retained. The portable check validates the pinned engine against its recorded digest, the rebuilt module against its page, and all 216,036 cells of the numerical export at absolute tolerance `1e-8`.
- The [offline simulator](../reference/simulator.html) preserves all embedded scripts, fonts, data and controls from the reference rebuild. Two third-party images and the validation sheets containing them are omitted. Follow [the original figure credits](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/evidence/README.md) for the source figures and reuse conditions. `node tools/check_offline.cjs` tests the packaged file and compares its download byte for byte with the recorded export.
- The notebook images are actual JupyterLab sessions with these portable chapters. Native application captures and diagrams remain different kinds of evidence. The external UTIL flight view can be regenerated as described in [Data access](../DATA.md#util).
- The complete third-party corpus, source PDFs, raw UTIL samples, downloaded packages, personal workspace state, temporary application profiles and intermediate build products are excluded. [Reading records](../../Evidence/Sources.md) supply page references and the exact steps for applying highlights to authorized copies.

The [portable inventory](../provenance/files.json) is the reference for `python run.py verify`. Git identifies the full public tree, including the inventory and preferences. The local reconstruction and the published research copy are separate.
