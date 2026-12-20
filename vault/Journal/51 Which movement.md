*51  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Seven codes, two keys

**Why a second archive?**  [[50 A motion label]] has one building and no reliable person split. [[Sources#Device-free radio · packet and trial evidence|ESP-Fi HAR]] supplies four sites, eight participant keys, seven codes and ten repetitions. All 2,240 examples are actions. It cannot test false alarms on an empty room.

**Integrity test**  `python src/esp.py` streams only MATLAB data from the pinned archive through UnRAR. [Code](../lab/src/esp.py) · [diff](../lab/history/development/51a-wifi-trials.patch) · [log](../lab/history/development/51a-wifi-trials.log) · [matrix spec](../lab/results/wifi/matrix.json). The reader checks the archive against its LFS SHA-256, directly extracts spot checks at intervals and site boundaries, verifies every sample shape and hashes the parsed arrays. There is no stochastic step.

The entire third site's 560 MATLAB files match their corresponding Git blobs, 80 for each [row](../lab/results/wifi/codebook.csv). Names diverge after the first code.

| Code | README | Test folder |
| --- | --- | --- |
| 1 | run | run |
| 2 | fall | walk |
| 3 | walk | jump |
| 4 | turn | squat |
| 5 | jump | arm_wave |
| 6 | squat | turn |
| 7 | arm_wave | fall |

**Decision**  Evaluate whether the seven numeric codes can be distinguished across rooms and people. A permutation preserves this test. A named action, safety event or specific hand gesture cannot be inferred. Neither source of names is independent scoring truth.

**Leakage audit**  Two pairs of identical 950 × 52 amplitude arrays occur under different participant keys. `2-1-1-10` matches `2-6-1-6` and `2-4-7-7` matches `2-8-7-10`. Exclude both members of each pair before splitting. The [ledger](../lab/results/wifi/trials.csv) retains all IDs for replication.

**Next**  Compare mean channel shape against [within-clip dynamics](../lab/results/wifi/trial-features.csv). Frequencies use cycles per clip. Sample counts alone do not establish a clock. Freeze test folds by site and participant.
