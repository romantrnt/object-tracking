*Trial B   /   Extension   ·   Noise seed 910244   ·   Jitter seed 2477*

# A gate can miss the harder fault

The +450 mm intervention in [[Synchronous gap]] gives a tempting answer. A simple gate rejects every biased sample. To test the boundary I repeated the [[Delayed fusion]] trajectory with 64 fresh draws, adding one of twelve offsets to the N1 and N5 observations. Each draw saw plain, hard-gated and Cauchy updates. Another 16 conditions isolate capture timing, geometry and correlated errors.

![[weak-bias.svg]]

*Fig. B1 · Left, median of per-draw worst tip errors in the two-second optical gap. Right, a range-by-range gate uses the current innovation variance. The biased-node fraction at zero offset is undefined because there is no corruption.*

| Added range | Plain peak | Hard gate | Cauchy | Biased rejected |
|---|---:|---:|---:|---:|
| 90 mm | 74.32 mm | 74.87 mm | 66.00 mm | 3.63% |
| 180 mm | 136.51 mm | 117.47 mm | 96.64 mm | 32.07% |
| 300 mm | 221.72 mm | 39.95 mm | 88.35 mm | 96.72% |
| 450 mm | 331.98 mm | 37.26 mm | 67.14 mm | 100% |

The worst hard-gate median among the sampled offsets occurs at **180 mm**. Increasing the injected bias eventually makes detection easier. Treat this as a sensitivity curve for the chosen anchor order and innovations. A single fault amplitude gives no assurance about the rest.

## Which stream was late?

With all captures replayed correctly the median peak is 35.24 mm. Applying only the radio at delivery yields 63.31 mm. Moving both optical streams to delivery instead yields 182.15 mm, and moving all three yields 170.51 mm. These effects need not add. Optical updates before the gap alter the starting state.

Jitter adds zero to four 10 ms ticks independently per external packet. The median with replay is 36.39 mm. With arrival-time updates it reaches 481.32 mm. This draws a fresh delay per packet but uses a common schedule across the 64 sensor draws. It cannot quantify all delay schedules.

## The shared survey failure

Add 30 mm to world X on **both** optical streams even while visible. The median moves from 4.10 to 32.47 mm. Passes fall from 64 to zero and mean NEES rises above 1,300. This complements the translation counterexample in [[Room and rays]]. Independent measurement noise cannot absorb a shared frame mistake.

[Design](../lab/results/extensions/design.json) · [All 3,328 trials](../lab/results/extensions/trials.csv) · [Summary](../lab/results/extensions/summary.csv) · [Paired comparisons](../lab/results/extensions/vs_plain.csv) · [Code](../lab/src/ablations.py) · [Notebook](../lab/notebooks/05-Bias.ipynb) · [[10 Clock test]]

[[Correlated faults]] changes the number of obstructed links while preserving per-anchor histories. It also constructs a packet that rejects the good ranges.
