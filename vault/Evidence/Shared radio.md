*Measured telemetry    /    MILUV v1    /    MT-002*    ·    [[Sources]]    ·    [[74 One exchange in two files]]

# What fits in 80 ms?

The rate that matters for an absolute update is the number of usable station observations of **this physical tag**, at their actual capture times. Two records from the same transaction provide one direct range. Observing another device is a relative constraint with its own uncertainties. A passive listener can contribute a different time-difference observation if its clock model is available.

![[shared-radio.svg]]

*Three recorded flights of three vehicles. The right panel shows the mean across vehicles and their spread. The lookback interval is open on the left. Each 10 ms query uses all active tags on that vehicle. Four distinct anchors within the interval give no guarantee of simultaneous coverage, acceptable geometry or low error.*

## Reconstruct the network

The [authors' data](https://doi.org/10.25452/figshare.plus.28386041.v1) include both endpoints of peer exchanges. Match the directed initiator and responder and six raw timestamps. Every duplicated peer exchange in these selections has equal time and range in the two files. Neither that equality nor the folder path identifies the moving radio by itself. Inspect [the matching procedure](../lab/experiments/paired/simultaneous.py), [counts](../lab/results/MT-002/transactions.csv), [pairs](../lab/results/MT-002/pairs.csv) and [timing](../lab/results/MT-002/clocks.csv).

| Radio configuration | Active rows → exchanges | Of which anchor ranges | Anchor ranges/s per vehicle | Slots seeing ≥4 stations over 80 ms, by vehicle |
|---|---:|---:|---:|---|
| One initiator per vehicle | 10,995 → 8,793 | 6,591 | 21.71–21.78 | 1,456 / 432 / 65 of 10,128 |
| Two | 9,448 → 6,751 | 4,054 | 16.69–16.76 | 0 / 528 / 384 of 8,119 |
| Two, obstacles and CIR logging | 440 → 317 | 194 | 0.80–0.86 | 0 / 0 / 0 of 7,528 |

For example, 2,202 extra rows divided by 8,793 exchanges inflate the apparent total by **25.04%**. A radio supplying about 22 scalar observations per second cannot be substituted directly for 20 complete nine-range vectors per second. CIR acquisition and the scene both change in the last record. This comparison cannot isolate an obstacle effect. The paper describes a roughly 4 × 4 × 3 m capture volume with no dynamic obstacles. [Gaps](../lab/results/MT-002/gaps.csv) · [All lookbacks](../lab/results/MT-002/coverage.csv)

## Which point is moving?

Evaluate the interpolated Vicon position and rotated tag offset at each anchor transaction. The reconstructed distance agrees with the distributed reference to within 0.001 mm at P95 for each vehicle and flight. Both calculations use the same reference system. Using the vehicle centre gives a 220–247 mm P95 discrepancy. Using the opposite offset gives over 420 mm. Actual calibrated ranges differ from the reference by **456–780 mm** at P95 across the nine vehicle–flight groups. These are scalar errors. They cannot be read as position or wall errors. [Lever-arm check](../lab/results/MT-002/geometry.csv) · [Anchor residuals](../lab/results/MT-002/anchors.csv) · [[Sensor calibration]]

## Use in this study

Only the observed schedule and station identities are transferred to the two-instrument simulation. Keep synthesized motion, independent range errors and the output policy explicit. [Schedule](../lab/results/MT-002/schedule.csv) · [Study definition](../lab/results/MT-002/study.json) · [[UWB]] · [[Passive deadlines]] · [[Two independent outputs]]

*Derived from Shalaby, Ahmed, Dahdah, Cossette, Le Ny and Forbes, MILUV v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include row matching, coordinate reconstruction, lookback queries and aggregate graphics.*
