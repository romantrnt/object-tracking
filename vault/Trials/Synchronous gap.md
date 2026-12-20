*Trial S   /   Instant capture and update   ·   Seed 271828*

# What changes when the ranges are wrong?

Generate 32 independent noise draws on one trajectory. Reuse the inertial data, prior errors, optical observations and underlying range noise across policies. Up to 1.5 s a 50 Hz pose constrains the [[Square root ESKF]]. Remove it for either 250 ms or 2 s. Only the selected range policies receive 10 Hz [[UWB]] bursts during this interval.

| Policy | Median 2 s peak | Passes / 32 | Mean NEES |
|---|---:|---:|---:|
| Inertial coast | 59.27 mm | 1 | 16.12 |
| Clean, 60 mm noise | 35.16 mm | 1 | 15.75 |
| +450 mm on N1 and N5 | 314.02 mm | 0 | 560.18 |
| Same offset, hard gate | 39.48 mm | 0 | 16.38 |
| Clean, assume only 20 mm | 48.62 mm | 0 | 42.31 |
| Same offset, Cauchy | 58.06 mm | 0 | 25.25 |

*Every row uses the same two-second gap. NEES compares the full 15-dimensional error to the reported covariance. The shorter-gap clean median is 4.57 mm versus 4.43 mm coasting. In both cases all 32 pass at 250 ms.*

Clean ranges improve 28/32 two-second comparisons. The median within-draw change is −21.30 mm, with a 95% paired percentile interval [−36.03, −13.58] mm. The number of passes stays at one. With the wrong assumed deviation the range variance is understated by a factor of nine. The resulting mean NEES reveals overconfidence even without a range offset.

The synthetic +450 mm bias is easy for a gate to identify. All biased returns are rejected and 0.22% of uncorrupted ranges are rejected too. [[Weak bias]] deliberately tests smaller offsets on a fresh path realization in the **delayed** experiment. Do not subtract those medians to isolate latency.

[Original filter](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.py) · [Source rows](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.json) · [Independent draws](../lab/results/sync/draws.csv) · [Paired differences](../lab/results/sync/paired.csv) · [Summary](../lab/results/sync/summary.csv) · [Parity](../lab/results/sync/against_source.csv) · [[09 Parity]]
