*10  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is the radio delay the whole problem?

**New experiment.** Run 52 conditions × 64 paired draws with seed 910244 on the delayed motion. Keep clean ranges through the gap unless explicitly changed. The jitter arm adds 0–40 ms in 10 ms increments per packet, seed 2477, identical across draws. The streams share one clock. “Receipt” deliberately places selected updates at the wrong time.

| Wrong timestamp | Median peak tip | Median paired increase |
|---|---:|---:|
| None | 35.24 mm | — |
| UWB only | 63.31 mm | 29.07 mm |
| Both pose streams | 182.15 mm | 148.65 mm |
| All three | 170.52 mm | See [paired effects](../lab/results/extensions/summary.csv) |

The effects do not add. In particular, the poses **before** the gap matter. With extra delay variation, capture-time replay gives 36.39 mm and receipt-time fusion 481.32 mm on the same draws and schedule.

**Surprise.** A 450 mm error on N1 and N5 is easy to identify. A 90 mm shift evades most rejection. The gate rejects 3.63% of the deliberately shifted ranges at 90 mm, 32.07% at 180 mm and 100% at 450 mm. Its median peak is **117.47 mm at 180 mm bias**, against 37.26 mm at 450 mm. Cauchy weighting beats hard rejection in the middle of this sweep and loses at large offsets.

**Decision.** Do not extrapolate from the conspicuous 450 mm case to a deployment. These are controlled range offsets, with no empirical multipath distribution. Additional comparisons include every third burst omitted, reversed anchor order, four anchors, two-level placement, a 150 ms transport delay and shared optical bias. They remain one-route simulations.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/ablations.py
```

[Design](../lab/history/runs/dev/extensions/design.json) · [Change](../lab/history/development/10-ablation.patch) · [Log](../lab/history/development/10-ablation.log) · [3,328 trial rows](../lab/results/extensions/trials.csv) · [Within-bias contrasts](../lab/results/extensions/vs_plain.csv)

The [[Weak bias]] sweep separates hard rejection from continuous weighting. [[Packet clocks]] explains why changing the time of an earlier pose can contaminate a gap.

**Next.** Feed the analysis a rigid body generated outside the estimator equations. Check a pivot and a translating rig in the installed physics engine.
