*68  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# What does a result look like one sample later?

An aggregate can conceal the first failure. Recheck [[Five consecutive outputs]] in time order and [[Phase continuity]] at a single radio packet. The notebooks rebuild the tests without importing the decision functions from the study.

**36.** [Numerical replay](../lab/notebooks/36-Confirmed.ipynb) · [inputs](../lab/results/wifi/return-cue.npz) · [seed and time grid](../lab/results/wifi/return-config.json). Route 0.72×, seed 202701, jitter seed 87, 32 matched draws. Sliding windows give a median first output of 30 ms. The fifth correct pose arrives at a median of 130 ms. The 1,437 subsequent emissions include 43 errors in 16 draws. Requiring twenty samples leaves only 31 confirmed draws and 711 later poses. A falling count of later misses alone can reward a short scoring window.

**37.** [Cycle enumeration](../lab/notebooks/37-Winding.ipynb) · [recording](../lab/DATA.md#phase). On archive example 2, hide the twelve packets between 252 and 265. Board 1 admits +37.222 mm under a 37.51 mm bound. The uninterrupted record gives −37.857 mm, one cycle away. Of 1,783 overlapping windows, 266 contain this class of error. At 0.35 m/s all the same windows admit multiple combinations. Only the erasures and bounds are artificial. The uninterrupted record is a continuity reference.

[New code](../lab/history/development/68a-repeat.patch) · [kernel and GUI run](../lab/history/development/68a-repeat.log) · [first index test](../lab/history/development/68b-index.log) · [corrected check](../lab/history/development/68c-entry.patch) · [launcher log](../lab/history/development/68c-entry.log). The initial link count included four DOI citations. Compare the complete ordered list of 37 notebook filenames to rendered chapter links. Opening the first chapter through the installed launcher succeeded. Both new notebooks also passed **Run All Cells** in a fresh JupyterLab session. See [[Instrument gallery|screens 28 and 29]]. Next, rebuild the whole laboratory in a new directory.
