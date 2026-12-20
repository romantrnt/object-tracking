*78  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Where do the current pairs disappear?

I measured the local [serial path](../lab/experiments/paired/delivery.py) with the same two requests on every tick, even for a solo run. [DT-001](../lab/results/DT-001/assumptions.json) uses noise draw 0, a warm-up, four orders from permutations and their reverse, seed 520723. The 18 plans produced 57,600 requests. [Log](../lab/history/development/DT-001.log) · [all durations](../lab/results/DT-001/ticks.csv.gz) · [digests](../lab/results/DT-001/digests.json) · [seal](../lab/results/DT-001/manifest.json).

With staggered optical delivery, 3,160 clear requests had two current answers but only 1,580 pairs still had fresh evidence at consumption. Faster delivery restored freshness. The worker then missed 369 of 3,200 deadlines. Skipping delayed radio processing only during recent optical coverage brought P99 finish time to 4.65 ms with no misses in that clear run. These tests score geometry at the request instant.

## A second time axis

A fast response can still land behind the moving tip. [DX-001](../lab/results/DX-001/assumptions.json) uses the same noise roots as [[77 The crossing between exposures]] and 32 draws in each of 14 schedules. I scored exactly the same eligible geometry at a later time once with a frozen pose and once with a constant velocity and angular rate forecast. [Change](../lab/history/development/78a-render.patch) · [run](../lab/history/development/DX-001.log) · [seal](../lab/results/DX-001/manifest.json).

At +10 ms the selective mixed case fell from 360 wrong outputs to 9 of 30,528. At +20 ms only 15,264 remained eligible. Forecasting just 10 ms in that case left 189 wrong outputs. Forecasting the full interval left six. Keep the timing and the sample count together. [[Presentation time]] gives per-device scores.

```bash
python experiments/paired/delivery.py DT-repeat
python experiments/paired/render.py DX-repeat
OT_RUN=PL-repeat python experiments/paired/plates_pair.py
OT_RUN=PL-repeat python experiments/paired/pair_view.py
```

The [figures](../lab/history/development/78b-plates.patch) and [Rerun view](../lab/history/development/78c-viewer.patch) use the archived run IDs. A [warning](../lab/history/development/78c-viewer.log) exposed a deprecated recursive clear. I [changed each entity](../lab/history/development/78d-clear.patch) to clear its own geometry through loss. [Second launch](../lab/history/development/78d-clear.log) · [file verification](../lab/results/PL-002/rerun/pair.verify.txt) · [[Instrument gallery]]. Next test what an actual image decoder can contribute to the binding.
