*60  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is a faster output also a better one?

**Test.** [[Passive position]] used all-file clutter and mean labels. I froze the projector on a separate NW–SE meander, fixed the plane at −0.50 m and required every reported fix to use only earlier packets. Compared a local single angle with an independently derived power scan, then reduced physical inputs and shortened the window. [Implementation](../lab/history/development/60a-fixed-calibration.patch) · [First run](../lab/history/development/60a-fixed-calibration.log). `python src/planar.py nw sw circle still walk`. The solver seed remains 12701.

**Challenge.** Different rates sampled different parts of the path. In `python src/planar_eval.py nw` I intersected timestamps, checked coverage on each native schedule and added trailing medians, gating, forward prediction and 4,000 ten-second block resamples. [Diff](../lab/history/development/60b-causal-control.patch) · [Results](../lab/history/development/60b-causal-control.log). The 504 matched times still show a P95 increase from 0.782 m at 1 s to 3.114 m at 125 ms. At 250 ms the gate withholds 27.5 s. The median withholds 3.0 s and outperforms simple prediction on P95. A still person reverses the full-spectrum tail gain.

**Presentation.** `python src/planar_plot.py` renders [both comparisons](../lab/history/development/60c-passive-plates.patch). Adjusted a label that touched the curve and included the standing capture in the title. [Correction](../lab/history/development/60d-deadline-labels.patch) · [[Passive deadlines]] · [Timing ledger](../lab/results/passive/poses-nw.csv).

**Next test.** Calibrate on an empty recording. If a simple presence statistic separates the empty and moving files, check whether the apparent signal persists on a still person and a nonhuman moving reflector.
