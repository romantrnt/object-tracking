*36  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Should a correction carry its own uncertainty?

**Question.** [[35 Shared faults]] showed that a hard choice can remove the wrong face. Integrate the unknown extra distance analytically and then carry its variance into the state. Use the same raw measurements, single-epoch innovations and five-tick replay for all ten methods. Keep a no-face ablation and a correction treated as certain.

```sh
export OT_RUN=dev
. tools/env.sh
python -m pytest -q -p no:cacheprovider tests/test_clusters.py tests/test_mixture.py
python src/mixture.py
python src/mixture_plot.py
python tools/workbooks.py 00 22
```

**Build.** [Change](../lab/history/development/36-mixture.patch) · [test and numerical log](../lab/history/development/36-mixture.log). Five tests include independent quadrature, tails, positive semidefiniteness and agreement with the general replay engine. New sensor seed 896369, rate factor 1.13, fault seed 409618, 256 draws in each of six conditions. Archive both the [individual results](../lab/results/mixture/draws.csv) and the [batch timings](../lab/history/runs/dev/mixture/timing.csv). Timings concern a vectorized group of 256 on a shared host. They cannot measure one system's latency.

**Result.** [[Positive range mixture]] reduces the all-nine median peak from 113.44 mm under hard face selection to 33.48 mm. The scattered and sign-flip cases give 73.71 and 93.05 mm. Both fail every full gap. Carrying variance generally improves the uncertainty diagnostic relative to treating the correction as certain. It need not improve the median. [Plots and integration notebook](../lab/history/development/36b-positive-check.patch) · [run](../lab/history/development/36b-positive-check.log).

**Next.** Read the actual time and sign conventions in the range-difference archive before computing errors.
