*76  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## How much history fits before the next frame?

The [experiment plan](../lab/experiments/retention/design.md) called for timing after checking numerical equivalence. In [[71 One range burst]], retaining 280 ms let in all 20 bursts and improved the median peak during the two-second gap. That assumed free computation.

[Timing change](../lab/history/development/73e-service.patch) · [run log](../lab/history/development/73e-service.log) · [original run](../lab/results/RT-002/manifest.json). Two warm-ups, then two permutations and their reversals, seed 6894. Time one physical CPU service path with `perf_counter_ns` on synthetic draw 0, seed 6319. The input schedules, 10 ms deadline, FIFO queue and 30 ms projection to a light slot are assumptions. Four repeats × 26 conditions × 420 requests = **43,680 measured calls**.

```bash
python experiments/retention/service.py RT-repeat
```

The clear view with 280 ms retained had 21 deadline losses in 1,680 requests despite about 1 ms median service. The corresponding 120 ms trace had none. In the dark, many scheduled slots could never have displayed a pose even with infinite CPU. [[Replay cost]] reports both denominators. [Figure source](../lab/experiments/retention/plates.py). The screen itself has not been instrumented. Next measure the simultaneous workload including the [[Device identity|two receivers]].
