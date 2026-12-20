# Can a reader reproduce the radio controls offline?

20 December 2026 · [[Lab Notebook]]

The [publication tree](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664) still has the public base revision `5e98fcf`. A fetch before these changes found the Pages branch at `622a68d`. These calculations are local. Keep the multi-gigabyte packet archives separate. Commit derived, attributed tables of sufficient observations and scores with an optional raw importer for each. Compare the outputs against the independent implementations before drawing a figure.

| Input and decision | Execution record | Result |
| --- | --- | --- |
| [[48 A path without time]] · score stored example 2 separately from a fresh decoder run | [First diff](../lab/history/development/63a-order.patch), [NumPy integer serialization error](../lab/history/development/63a-order.log), [fix](../lab/history/development/63b-serialize.patch), [retest](../lab/history/development/63b-serialize.log) | 1,664 positions. Reversing the sequence preserves 14.63 mm shape P90. Elapsed-time P90 moves from 16.35 to 340.15 mm. |
| [[Blackout indicator]] · preserve the original filter while adding timing variants | [Joseph implementation](../lab/history/development/63c-reentry.patch) · [run](../lab/history/development/63c-reentry.log) · [seed and scenario settings](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/reentry.py) | Original chain files unchanged. 4,480 shared draws agree exactly with the square-root implementation on sent, wrong and first return. |
| [[Local radio calibration]] and [[Presence by the clock]] · same cut and full-session holdout | [Office importer](../lab/history/development/63d-office.patch) · [log](../lab/history/development/63d-office.log) | 48 rows across links, methods and calibrations. All 850 schedule and activity decisions match, including two uses of the short negative control. |
| [[Passive position]] and [[An empty room]] · raw bearings before the position fit | [Packet importer](../lab/history/development/63e-passive-import.patch) · [four recordings](../lab/history/development/63e-passive-import.log) · [offline scores](../lab/history/development/63f-radio-checks.log) | 556 one-second groups, P95 0.77479 m against group mean. The same data give 0.82242 m against final position. Two consecutive threshold crossings flag 424 of 560 walking seconds and 0 of 2,605 empty seconds. |

### Why a one-count mismatch matters

The [initial comparison](../lab/history/development/63g-compare.log) found two differences among 63 gap configurations. The [phase table](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/phase.csv) comes from the archived MAT file. The [[Phase continuity]] sweep uses peaks re-extracted from raw CIRs. 162 phase entries differ by more than 0.1 mrad. Between packets 1110 and 1114, the first board gives −4.07161 versus −4.09746 mm. Add one 75.07950 mm period. The resulting alternatives straddle the 70.9968 mm bound. At 0.65 m/s and 4 mm allowance, 525 archived windows and 524 reprocessed windows survive. The other change is in the opposite direction, packets 2061 to 2066. [Exact windows and input hashes](../lab/results/comparison/measurements.json).

Separate the inputs and recount every candidate on the archive. A [second pass](../lab/history/development/63h-phase-inputs.log) also caught last-digit differences after printing timestamps twice. Allow 2 ns in that table and keep integer outcomes exact. The [final comparison](../lab/history/development/63i-matched.log) passes. The largest planar coordinate difference is 0.049 mm across four heights after exporting rounded bearings and solving again.

### Commands

From the publication tree run `python docs/order.py`, `python docs/reentry.py` and `OPENBLAS_NUM_THREADS=1 python docs/radio_checks.py`. Optional raw paths use [UTrack3D](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/order.py), [two office archives](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/office_import.py) and [four array records](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/passive_import.py) indexed in [[Sources]]. Run `export OT_RUN=dev`, `. tools/env.sh` then `python tools/compare_measurements.py` from the [independent directory](../lab/README.md). [Comparator](../lab/tools/compare_measurements.py) · [last patch](../lab/history/development/63i-matched.patch).

**Next** · Let readers change the scoring clock, phase bounds, return policy, target height and decision threshold. Check each translation against these rows.
