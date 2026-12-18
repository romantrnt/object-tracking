# Reading a sensor trace

[Open at 4.098 s](https://romantrnt.github.io/object-tracking/?lang=en&moment=radio#fusion) · [Русский](https://romantrnt.github.io/object-tracking/?lang=ru&moment=radio#fusion) · [中文](https://romantrnt.github.io/object-tracking/?lang=zh&moment=radio#fusion)

The estimator runs on 2 ms ticks. Measurements use the same time origin. The clocks, their offsets and transport delays are known in this numerical experiment. A real device integration would have to estimate the clock mappings, preserve measurement timestamps and track latency separately. See the [field protocol](fieldwork.md).

## Three observations to reproduce

1. **Keep the same measurement.** Select the first UWB correction and increment the delay from 48 to 50 ms. The capture time remains 4.050 s. The clock moves from 4.098 to 4.100 s. History now spans 25 model steps instead of 24. A recorded step can also contain an optical correction.
2. **Keep the same delivery delay.** Reset to the first UWB correction. Change 20 Hz to 10 Hz. There is no longer a fix captured at 4.050 s. The next accepted fix arrives at 4.148 s. In the 12 s reference run this leaves 19 accepted packets instead of 39.
3. **Keep the same physical motion.** Select the long gap. The purple and grey traces run identical trajectories and errors. The grey trace suppresses all radio observations. During this gap one run has IMU and UWB, the other only IMU. The current trace includes input freezes and changes to anchor availability. At 5.748 s the two reference errors are 261.1 and 471.7 mm. Radio cannot correct rotation here.

## Files and units

- [radio.csv](radio.csv) is the default blackout trial. Each row represents one UWB delivery. A skipped packet is recorded with an empty axis mask expressed as zero.
- [rates.json](rates.json) changes rate or delay individually. The 20 Hz, 48 ms trial is the common baseline. Times are milliseconds from the start of the loop. Page 33 subtracts 4,000 ms for the first correction time relative to occlusion.
- [events.json](events.json) uses tick indices. Multiply indices by two to obtain milliseconds. Its duration field is already in milliseconds.
- The interactive CSV includes 6,001 data rows for the current 12 s run. The downloaded file includes applied inputs, geometry, gate flags and the following diagnostics.

| Browser field | Meaning |
|---|---|
| `loss_mask` | Inputs unavailable at capture. IR = 1, Lighthouse = 2, UWB = 4, IMU = 8 |
| `arrivals_mask` | Inputs delivered on this tick, using the same bits. A delayed packet can arrive while a source is blocked |
| `uwb_axes_mask` | Accepted components of a delivered UWB fix. X = 1, Y = 2, Z = 4 |
| `uwb_capture_optical_age_ms` | Age at the historical state when the UWB packet was processed. Read only on delivery ticks |
| `uwb_dx_mm`, `uwb_dy_mm`, `uwb_dz_mm` | Position changes applied at the capture time, before replay |
| `uwb_hz`, `uwb_lag_ms` | Configured rate and transport delay |
| `optical_age_ms` | Age of the latest optical observation in the current estimate |
| `age_ok`, `wall_output` | Optical age at most 80 ms, then the additional test of being on the finite wall |

## Where a packet enters the estimate

[The Rust loop](../src/lib.rs) records an input at its capture tick when the packet arrives. For a late packet, it rolls back to just before the earliest affected tick. It then applies motion, camera, Lighthouse and UWB updates in that order where available. The integrator uses synthetic increments derived from the known trajectory. The exact starting pose and velocity are given. Frame zero is initialization and is excluded from delivery counts. Packets arriving after 12 s are outside the observation window.

For each eligible position axis the UWB update is **0.055 × (observation − estimate)**. It requires an optical age of at least 24 ms at the historical state and a residual no greater than 400 mm in absolute value. No velocity or angle is directly updated by that fix. The 80 ms output gate uses a different age, at the present tick. An accepted radio update cannot reopen that gate.

The log counts each packet once, when delivered. If a short radio delay precedes an optical packet from the same time, a later replay can change the historical decision. The log preserves what was known at receipt. It never counts replay steps as additional observations. Similarly, replay does not change points already projected. Display prediction and drawing smoothing are separate demonstrations.

## Reproduction and limits

Run `sh docs/reproduce.sh` from the repository root. [The Node driver](experiment.mjs) checks the timing, axis masks and packet counts of the compiled WASM module. [The chart](../web/fusion.js) copies the Rust diagnostic buffer before running the second trajectory. The underlying [data reduction](../web/measure.mjs) scans all samples, including those hidden by the output gate.

All frequencies are model parameters. The 5–100 Hz radio sweep uses a fixed gain per update, so changing the rate also changes the total correction over time. Radio input consists of noisy positions. No range solver, antenna layout error, interference or NLOS bias is simulated. A genuine installation must be characterized separately for each grip, location, speed and obstruction.
