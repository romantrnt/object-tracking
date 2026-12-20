*Matched schedules  /  simulation   ·   [[39 Portable experiments]]*

# A lower error with half the timeline missing

A filter sees one second without any absolute observation, then two simultaneous pose updates every 40 ms for a second. Demand an optical age at most 80 ms. Every retained tip meets 20 mm. The rule withholds **930 ms** out of two seconds per trial.

| Schedule | Updates | Output age rule | Within 20 mm / requested | Complete runs |
|---|---:|---|---:|---:|
| Shared loss | 50 | All ticks | [12,216 / 12,800](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/budgets.csv) | 37 / 64 |
| Shared loss | 50 | ≤80 ms | 6,848 / 12,800 | 0 / 64 |
| Redistributed | 50 | ≤80 ms | 12,800 / 12,800 | 64 / 64 |
| No poses | 0 | ≤80 ms | 448 / 12,800 | 0 / 64 |

The denominator is 200 requested samples at 100 Hz times 64 paired draws. With all shared-loss ticks kept, 95.44% are within 20 mm and the sample maximum is 43.19 mm. There is no latency in this isolation test. The last correction before the test occurs at 1.48 s. The shared outage starts at 1.50 s. The last allowed state before the long gap is at 1.56 s inclusive. Dropping observations cannot improve the state already computed.

## One draw, one use

Move one of the two surviving streams 100 ticks earlier. Retain every error vector once, with unchanged velocity and bias histories. The median of 64 unmasked tip peaks falls from 18.19 to 5.37 mm. A single 25 Hz stream with different noise draws also passes 64 of 64 trials here. The experiment supports complementary uptime. It does not establish a benefit from a brand or the act of renaming a channel. [[Sensor diversity]] provides the matched controls.

The sampled maximum remains the primary test. Also report **20 mm during 95% of requested time**, count excursions above **100 mm** and assess **50 mm at the wall** as distinct exploratory diagnostics. No frequency of rare excursions is established by these choices. Absolute centre position, tip, angular error and projected point have separate columns. [All 768 trials](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/budget-trials.csv) · [Sensor ages](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/budgets.json) · [[Runtime pose]] · [[Release rule]].
