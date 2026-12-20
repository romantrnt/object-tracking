*55  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the decision transfer to another receiver?

**Question**  Can the higher vote in an empty test room be corrected by calibrating a scalar threshold alone? What happens if the same four models see another chip family? Re-open the raw records underneath [[51 Which movement]] before assuming a clock. No RF or optical measurements were taken locally.

1. The [first stream reader](../lab/history/development/55a-cross-chip.patch) stopped on [blank payloads](../lab/history/development/55a-cross-chip.log). There are 445,034 separator lines made entirely of commas. Discard only verified empty rows.
2. [Parse and cross-check](../lab/history/development/55b-empty-lines.patch) · [clock failures](../lab/history/development/55b-empty-lines.log) · [intermediate inventory](../lab/history/runs/dev/wifi/c3-clocks.csv). Every 950 × 52 magnitude matrix agrees with the raw prefix. Keeping only strictly advancing clocks at this stage would reject 462 clips, 249 from the office.
3. [Exact repeated observations](../lab/history/development/55c-repeated-suffix.patch) · [run](../lab/history/development/55c-repeated-suffix.log). Remove repeats only when the receiver tick, signal payload and RSSI all match an earlier row. Check suffix structure, per-file cadence and unique first 100 packets across keys. The only repeated prefixes are the four already excluded.
4. [Transfer and paired controls](../lab/history/development/55d-chip-tests.patch) · [run](../lab/history/development/55d-chip-tests.log) · [figure](../lab/history/development/55e-thresholds.patch). Fit the existing 128-tree model with seed 12701, use the original link threshold and compare with 120 known-empty target seconds. Refits on clean prefixes test the earlier seven-code result.

**Reproduce**  `pytest -q tests/test_chip.py && python src/chip.py && python src/chip_transfer.py && python src/chip_plot.py`. [Receiver parser](../lab/src/chip.py) · [transfer code](../lab/src/chip_transfer.py) · [configuration](../lab/results/wifi/cross-chip.json).

**Evidence**  [[Local radio calibration]] · [raw audit](../lab/results/wifi/c3-audit.csv) · [windows](../lab/results/wifi/c3-unique.csv) · [one-second decisions](../lab/results/wifi/c3-decisions.csv) · [clip estimates](../lab/results/wifi/c3-clips.csv) · [calibration](../lab/results/wifi/air-calibration.csv) · [duration sensitivity](../lab/results/wifi/c3-sensitivity.csv).

**Decision**  Keep the 47.63% result tied to the original supplied matrix. The clean-prefix result is 47.94%. A 120 s local threshold improves the mean but the data have one empty episode per link. Hardware, setting and activity remain confounded. The next test isolates whether joint-based metrics could certify a wall hit at all.
