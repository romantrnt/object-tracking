*26  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is a clear station enough to resolve a moving receiver?

**Premise.** The room switch in [[Lighthouse]] accepts one clear upper station. [[25 Grip sweep]] tests the outgoing optical path. Replace the incoming pose abstraction with an idealized plane-crossing model to test the difference between a clear line and a stable solve. No commercial protocol is inferred.

**Design.** Use all 6 s from the [rail table](../lab/results/mujoco/rail.csv). Generate 300 windows, 96 candidate plane crossings each. Perturb event times by 0.5 µs RMS per reading, seed `262070`. Estimate six degrees of freedom even though the fixture is constrained. A two-joint fit would inject mechanical knowledge into a tracking test.

~~~sh
python src/sweeps.py
python src/sweep_checks.py
python tools/workbooks.py 00 14
~~~

**First pass.** All 300 single-station windows have rank six. Only 279 converge and 21 meet 20 mm at the tip. The pair N1/N3 behind the screen gives exactly the N3 mask. With four open stations, grouping events at a common pose instead of accounting for motion increases tip P95 from 1.36 to 5.08 mm.

[First change](../lab/history/development/26-receiver.patch) · [Log](../lab/history/development/26-receiver.log) · [Inputs](../lab/results/sweeps/input.npz) · [Reference](../lab/results/sweeps/truth.npz) · [Fit](../lab/results/sweeps/fit.npz) · [Per-frame results](../lab/results/sweeps/frames.csv)

![[sweeps.svg]]

*Fig. 26 · Individual events for a frame centred at 1.57 s. The right side compares local uncertainty with realized errors in separate coordinates.*

**Second pass.** After inspecting the singular values I chose a 10 mm diagnostic threshold. It rejects every one-station or rear-only window. It admits every frame with a 4 µs station offset. The wall passes fall from 133 to 9. An independent simulated static survey, seed `26135`, estimates 3.947 µs using 48 points. Sixteen reserved points yield 0.477 µs RMS. Correction recovers 132 passes.

[Diagnostic](../lab/history/development/26b-sweep-check.patch) · [Output](../lab/history/development/26b-sweep-check.log) · [Survey](../lab/results/sweeps/phase.npz) · [Decisions](../lab/results/sweeps/gated.csv) · [Legend and notebook](../lab/history/development/26c-sweep-book.patch) · [Rerun](../lab/history/development/26c-sweep-book.log) · [Notebook 14](../lab/notebooks/14-Sweeps.ipynb)

**Decision.** [[Sweep observability]] separates readiness from timing calibration. Keep this diagnostic outside the reference estimator. Next inspect the pose delivered to the renderer, including the semantics of a missing packet.
