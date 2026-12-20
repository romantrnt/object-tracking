*03  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a smaller peak buy a later failure?

The [Rust loop](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/lib.rs) integrates a trajectory with synthetic increments. I wrote a second solver in position, velocity and angle **errors**. The truth acceleration cancels with the reference when IMU increments arrive. During a freeze the missing reference change enters with the opposite sign. A short ring retains errors and optical age. At every publication, the known packet set follows from capture plus delay. This provides a different implementation of the same deterministic equations.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
nice -n 10 python -u src/timing.py
```

**First run.** All browser columns agreed to $8.8\times10^{-11}$ or better. The 16 sensor masks, 12 cadence/lag settings, 165 paired onsets and 990 recovery epochs matched reference precision. The CSV reader reported a deprecation warning for explicit float precision. That option will be removed and the checks repeated.

| Loss from 4 to 6 s | First >20 mm | Peak tip | First tip back |
|---|---:|---:|---:|
| Both optical paths | 4.198 s | 330.94 mm | 97.00 mm |
| Plus radio | 4.232 s | 605.89 mm | 181.47 mm |

So the radio reduces this peak while bringing the first breach **34 ms earlier**. An age-only restart admits a 192.91 mm wall error at 6.008 s. Counting fresh delivery epochs instead, the third epoch has no tip failures across the 33 original 2 s onsets. The largest wall error there is still 29.42 mm.

[Implementation](../lab/src/timing.py) · [Diff](../lab/history/development/03-timing.patch) · [Run log](../lab/history/development/03-timing.log) · [Event trace](../lab/results/timing/events.csv) · [Paired runs](../lab/results/timing/paired.csv) · [Restart scores](../lab/results/timing/restart_policy.csv) · [All fields](../lab/results/timing/validation.json)

The first-crossing plot in [[Fixed gain replay]] isolates the early failure. The [[Packet clocks]] ledger distinguishes capture from publication.

**Next test, fixed before running.** Score epochs 1–6 on 64 additional even-millisecond onsets drawn without replacement from 1–8 s, excluding the original 33, with seed 4108. Use losses of 1.5, 2, 2.5 and 3 seconds. Count a failure anywhere in the first 100 ms including the restart sample. Release on packet evidence alone. Truth is for scoring. The route remains shared, so this is a sensitivity test.
