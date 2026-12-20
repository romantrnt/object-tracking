*64  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## What counts as recovery?

The first pose after an optical return can miss. Measure the fifth consecutive accurate emission offline. Do not feed the score into the receiver. Existing independent [traces](../lab/results/wifi/return-cue.npz) preserve all five schedules. Use them directly, with [the original settings](../lab/results/wifi/return-config.json). Keep the two implementations separate.

1. Added a per-policy time profile and a five-sample retrospective score to the [public calculation](../lab/history/development/64a-confirm.patch). [First check](../lab/history/development/64a-confirm.log) shows 10 ms to the first pose and 110 ms to P95 of the fifth on the original biased schedule.
2. Applied a separate convolution to the square-root results. [Independent diff](../lab/history/development/64b-streak.patch) · [output](../lab/history/development/64b-streak.log). The slow trajectory still fails **43 times after the streak**. An initial plot ending at +180 ms hid nearly all of that second burst.
3. Extended the view to +400 ms, counting all later errors to the end of each trial. [Revised run](../lab/history/development/64c-later.log). Comparison of 28,800 entries across 5,760 matched rows is exact, including later failures. [Test](../lab/history/development/64d-followup.patch) · [result](../lab/history/development/64d-followup.log).

Run `python docs/reentry.py` in the [publication tree](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664). From the lab with `OT_RUN=dev` and `. tools/env.sh` use `python src/confirmed.py` then `python tools/compare_measurements.py`. [[Five consecutive outputs]] gives denominators, horizons, gate controls and limitations. **Next** · compare the translated canvas and print diagrams against the same counters.
