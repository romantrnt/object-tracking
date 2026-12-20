*49  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the prior help choose a phase branch?

[Tracker code](https://github.com/yifeng361/UTrack3D/blob/d3e36b5bcde310cb2da8e06e4f2facb90016f7ee/utils/Tracker.py#L335-L408) and the elapsed-time audit in [[48 A path without time]] raised a question about the increment after a lost peak. Inspect the returned phase before judging XYZ. Fix all peak choices across algorithms. The experiments are exhaustive over eligible windows and need no random seed.

```bash
export OT_RUN=dev
. tools/env.sh
python -m pytest -q -p no:cacheprovider tests/test_reentry.py
python src/reentry.py
python src/branches.py
python src/phase_plot.py
python tools/workbooks.py 00 28
python tools/install_books.py
```

1. Build a [constant-rate witness and independent replay](../lab/history/development/49a-phase-memory.patch). The original phase recurrence and the archive's own hash-checked position solver recover all three replayed paths within $10^{-9}$ m. The test without missing packets agrees across all policies. [Log](../lab/history/development/49a-phase-memory.log) · [input selection](../lab/results/channel/gap-config.json).
2. On 27,837 [overlapping windows](../lab/results/channel/erasures.csv), keep the last five valid observations, hide 1–12 consecutive slots on all boards, then reveal the next usable phase. With twelve missing slots, the five-sample slope disagrees by more than half a wavelength on 217 of 3,866 returns. The shortest branch disagrees on 1,118. The uninterrupted path is a control, not truth. Test comparison logic with explicit erasures, retaining the forecast failure cases.
3. Natural failures give the opposite warning. In example 3 the projected phase leads to unbounded position drift in a moving local search box. [All 587 later samples](../lab/results/channel/desk.csv) fall outside the declared desk envelope. The [fixed calibration and refitted calibration](../lab/results/channel/phase-scores.csv) also disagree substantially. A successful channel identity alone was insufficient.
4. [Count admissible integers](../lab/history/development/49b-phase-support.patch) before accepting a packet. The [guard and tests](../lab/history/development/49b-phase-support.log) include even the case that passes a uniqueness check under an invalid physical assumption. [[Phase continuity]] quantifies availability. [Plate and notebook](../lab/history/development/49c-phase-controls.patch) · [execution](../lab/history/development/49c-phase-controls.log).

Keep a validity check and an independent restart path. A separate question remains for radio that observes the environment without an instrumented tag. Look for empty controls, distinct sites and a real failure label before using that signal in the pose filter.
