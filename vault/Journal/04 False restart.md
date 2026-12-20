*04  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# The peak comes 28 ms after release

**Hypothesis.** A third distinct optical delivery might protect the first 100 ms of output. [[03 Replay]] fixed the evaluation before the run. New phase samples share the same motion and error waves as the training set.

![[return-test.svg]]

*Fig. 1 · Left, a magnified view of recovery after a 2.5 s loss. Gray shows the scoring interval. The red rule is the 20 mm tip limit. Right, any tip excursion among 51 frames versus failure at release.*

| Loss | Tip failure at third delivery | Any failure through +100 ms | Worst tip | Worst wall |
|---|---:|---:|---:|---:|
| 1.5 s | 0/64 | 0/64 | 11.41 mm | 30.77 mm |
| 2.0 s | 0/64 | 0/64 | 17.02 mm | 36.35 mm |
| 2.5 s | 0/64 | 54/64 | 27.80 mm | 47.25 mm |
| 3.0 s | 19/64 | 64/64 | 45.25 mm | 57.64 mm |

**Counterexample.** Mask 3, loss [4.322, 6.822) s. At 6.842 s the Lighthouse packet gives the third delivery. The tip error is 13.18 mm. At 6.870 s the tip misses by 27.80 mm while optical age is only 14 ms. Even waiting for six deliveries leaves 54 failures out of 64 for 2.5 s. This rejects a universal packet-count release rule on the simulated path.

**Implication.** A position residual can cross zero while an erroneous velocity carries the trajectory past the target. Inspect that mechanism before recommending a release policy. Keep a separate continuity score, including every withheld slot.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/restart.py
python src/return_plot.py
```

Seed 4108 · [Test change](../lab/history/development/04-onsets.patch) · [Plot change](../lab/history/development/04b-plot.patch) · [Run log](../lab/history/development/04-onsets.log) · [All 1,536 decisions](../lab/results/timing/unseen_onsets.csv) · [Short trace](../lab/results/timing/counterexample.csv) · [Policy table](../lab/results/timing/unseen_policy.csv)

[[Release rule]] collects the phase results and the subsequent intervention. The first causal experiment is [[07 Refit]].

**Next.** Check the instantaneous geometry behind the assumed observations. Then test the velocity explanation with a direct counterfactual.
