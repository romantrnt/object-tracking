*73  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# What survived the clean build?

The first attempt stopped at step 28. See [[69 A clean directory]]. The second began at 09:53:49 UTC and sealed at 10:19:15 UTC. **122 of 122 steps completed.** No earlier output folder served as its numerical input. The comparison set was frozen from [[Public edition]]. The source under test remained `5e98fcf`.

[Commands and timestamps](../lab/results/execution.json) · [source snapshot](../lab/provenance/OT-002.json) · [seeds and data origins](../lab/results/inputs.json) · [versions](../lab/results/environment.json) · [ordered log](../lab/history/development/OT-002.log) · [step logs](../lab/results/logs) · [checks](../lab/results/validation.json) · [manifest](../lab/results/manifest.json).

| Independent check | Evidence |
|---|---|
| Browser export | [6,001 rows × 36 columns](../lab/results/browser/installed-blackout.csv) against the [timing model](../lab/results/timing/blackout.csv). Maximum absolute difference 8.79 × 10⁻¹¹ in the native column units. |
| Peak tip error | [12 synchronous cases](../lab/results/sync/against_source.csv) and [8 delayed cases](../lab/results/chain/against_source.csv). Largest median difference 3.52 × 10⁻¹¹ mm. |
| Later edition | [15 series](../lab/results/comparison/new-chapters.json) and [20 series](../lab/results/comparison/measurements.json) with 16,840 and 123,192 compared values. The [input discrepancy](../lab/results/comparison/measurements.json) remains explicit. |
| Applications | 56 figures, 29 screenshots, 38 executed notebooks including the index, 148 code cells, 10 Rerun files and 1,811 MCAP messages. [[Instrument gallery]] |
| Separate checks | [38 tests](../lab/results/logs/tests.log) and [15 upstream tests](../lab/results/reference/rebuild.log). [The installed index](../lab/history/development/73b-launch.log) opened all 37 chapter links as a list. Following the first opened the actual experiment. |

```bash
export OT_RUN=OT-002
bash open.sh verify
. tools/env.sh
python tools/protocol.py verify --inputs
```

[Verification log](../lab/history/development/73c-verify.log). All 1,184 archived outputs and 337 inputs passed. Manifest SHA-256 `ed625fb7def683b753da21a4eef46206ebdd9a9e55819e8e7e238df18c9e3950`. Start a fresh reproduction with `bash run.sh YOUR-NEW-ID`.

**Reader links.** Of 243 unique non-journal targets, 225 files matched byte for byte. One target is a directory. Three MCAP streams have identical topic, time, sequence and payload per event with different run metadata. Ten Rerun containers were checked individually. Two designs added empty optional fields. Of two differing tables, one changed in measured batch duration and the other in 12 statistics by at most 1.01 × 10⁻¹². [Detailed comparison](../lab/history/development/73d-review.log). Reader notes now link to the sealed result. The earlier journal retains the development trail.

This confirms numerical reproducibility, including failures. It cannot certify one device in a real room or solve [[72 Which instrument came back]].

The isolated portable test in [[82 Another directory]] separates executable hashes from the numerical and packet comparisons.
