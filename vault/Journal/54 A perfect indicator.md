*54  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can knowing the obstruction help the current output?

**Hypothesis**  [[52 Transfer across antennas]] shows that a radio link detects motion in some conditions. Pairing its records with an unrelated drawing would invent synchronization. Instead give the existing filter a perfect simultaneous optical-loss bit at zero latency, then use it only at release.

**Initial run**  `pytest -q tests/test_cue.py && python src/cue.py` · [code](../lab/src/cue.py) · [change](../lab/history/development/54a-cue.patch) · [log](../lab/history/development/54a-cue.log) · [seed and thresholds](../lab/results/wifi/cue-config.json). Seven scenarios. The tip and forecast arrays agree with the saved replay at a tolerance of 10⁻⁸ mm plus 10⁻¹⁰ relative. [Matched random expectation](../lab/results/wifi/cue-benefit.csv) · [emission ledger](../lab/results/wifi/cue-totals.csv) · [first and sustained return](../lab/results/wifi/cue-return.csv) · [delayed mask](../lab/results/wifi/cue-delay.csv).

**Surprise**  Given optical age ≤80 ms, the perfect veto removed zero of 88 wrong published samples. A delayed bit appeared better. It covered the transient **after** the first pose, so test a direct timer.

**Intervention**  `pytest -q tests/test_after.py && python src/return_cue.py && python src/cue_plot.py` · [causal timer](../lab/src/return_cue.py) · [code changes](../lab/history/development/54b-after-return.patch) · [run](../lab/history/development/54b-after-return.log) · [figure](../lab/history/development/54c-cue-plot.patch) · [profiles and seeds](../lab/results/wifi/return-config.json) · [traces](../lab/results/wifi/return-cue.npz) · [per draw](../lab/results/wifi/return-draws.csv).

**Decision**  [[Blackout indicator]] shows one remaining error at matched coverage, then a failure of fixed 90 ms on two new profiles. Gating biased ranges upstream generally preserved more correct output. A motion-only warning has no demonstrated incremental value for a stroke. Test transfer and the physical support boundary before any hardware proposal.
