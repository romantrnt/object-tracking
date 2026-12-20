*82  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Can a second working directory reproduce the release?

The [original run](../lab/results/manifest.json) includes installed applications and a specific local layout. A portable lab should also work from relative paths, with the compiled reference and external acquisitions isolated. Test the numerical chain, the actual browser export and the receiver contract separately. This checks the same computer and toolchain with a second directory and matched data. Fresh acquisition on a different platform remains open.

### Separate the two executables

The first portable run failed on the final assertion. Replacing the installed reference with the published one had introduced an invalid equality. The pinned binary begins `130a436d`, the rebuild `866ad73a`. [[02 WASM export]] already showed how to compare these. Reconstruct the failed assertion from its trace, verify the pinned hash against the archived pin and the fresh executable against the fresh page. Keep the test of **216,036 numerical fields**. Do not inherit the browser output for the full run.

[Failure, rerun and validation](../lab/history/development/82a-portable.log) · [reconstructed test change](../lab/history/development/82a-portable.patch) · [portable validator](../lab/tools/validate.py)

The corrected test passed against the first run's existing files. A second full run followed from **11:28:50 to 11:55:38 UTC**. All 119 steps finished. The maximum absolute element difference was 8.67 × 10⁻¹³ between browser exports and 8.79 × 10⁻¹¹ against the separate numerical replay. These are differences over columns of mixed dimensions. For the matched blackout median peaks the largest difference was 3.52 × 10⁻¹¹ mm. [[73 What survived the clean build]] records the original application tests separately.

### What reproduced exactly

| Comparison with OT-002 | Outcome |
|---|---|
| Manifest of the fresh run | 859 files verified |
| Identical bytes | 300 CSV, 143 NPZ, 56 SVG, 9 compressed tables, 4 scene XML, 2 PLY and both OSC fixtures |
| Host-dependent time | 440 and 1,200 rows matched after separating `batch_ms` |
| Three MCAP files | The compressed bytes differ. All 1,811 decoded records matched in order, including schemas, channels, both timestamps and payloads. |
| Executed chapters | 38 notebooks, 148 code cells. Execution metadata can differ. |

[Comparison tool](../lab/tools/compare_archive.py) · [record and export checks](../lab/history/development/82c-offline.log)

### What the reader opens

Two third-party figure excerpts are linked at source in the offline copy. A first check mistook a dynamically constructed drawing URL for a photograph. A second check targets the literal image elements and requires identical scripts. The first launch could not resolve Playwright after changing the lab root. Supplying its existing module directory fixed the launch. Offline Chromium stepped from 4.098 to 4.118 s, moved the delayed packet to 4.100 s and back, switched theme and exported **2,323,829 identical bytes**. [Offline browser test](../lab/tools/check_offline.cjs).

The separate [paired run](../lab/history/development/82b-pair.log) repeated 66 schedules. All five score tables passed the numerical comparison. The independent consumer checked 25,600 addressed messages, the 16 solo comparisons and two order controls. Incorrect assignment remains detectable in the negative controls. See [[Two independent outputs]].

```bash
# From vault/lab after the full installation
python run.py full verify-002
python run.py check-run verify-002
python tools/compare_archive.py runs/verify-002
node tools/check_offline.cjs
python run.py pair DP-archive
python run.py check-run DP-archive
```

The [portable plan](../lab/README.md) preserves the reference seed and uses fresh output directories. The paired schedules keep roots 308221 and 935371. A public download and a clean reader checkout still need separate verification.
