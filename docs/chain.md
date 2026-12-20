# One motion, four streams and a delayed display

[Interactive trace](https://romantrnt.github.io/object-tracking/?lang=en#chain) · [Report, pp. 49–56](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=49) · [Code](chain.py) · [Trace](chain.csv) · [All trial peaks](chain.json)

## Three different questions

* [The main Rust simulation](timing.md) asks when to withhold an output. It accepts a radio position and uses fixed gains. Its packet rates and restart rules belong to that simulation.
* [The inertial study](inertial.md) isolates drift, range bias and consistency using one pose source. Its motion and time model differ from this experiment.
* Here the same 15-error-state filter receives **two delayed optical poses and individual UWB ranges**. The experiment asks how much time alignment matters and whether a display forecast helps. Estimates continue even when wrong so that failure stays visible. No held output conceals a peak.

The [MEMS illustrations](https://romantrnt.github.io/object-tracking/?lang=en#imu) and [one-axis Rust calculation](../src/studies.rs) isolate the measurement principles. The four-stream viewer replays the Python calculation described below. Changing an illustrative tilt slider does not change the eight recorded modes.

## Follow the first five ticks behind the screen

The body frame has its origin at the IMU. A positive body Y axis points to the tip at +180 mm. The radio tag is at −80 mm. A pose gives both position and attitude. A single range gives the distance from one anchor to the tag. A rotation about the tag can leave all nine distances unchanged while moving the tip.

| Stream | Capture period | Delay | Observation and per-axis standard deviation |
|---|---:|---:|---|
| IMU | 10 ms | 0 | Specific force 0.060 m/s² and angular rate 0.006 rad/s |
| IR cameras | 20 ms | 10 ms | Position 4 mm and local rotation 0.18° |
| Lighthouse | 40 ms | 20 ms | Position 7 mm and local rotation 0.30° |
| UWB | 100 ms | 50 ms | Nine scalar distances with 60 mm independent noise each |

These are controlled inputs on one clock. Real pose streams may share inertial data or common calibration error. Treating correlated outputs as independent would overstate the evidence. In this experiment both pose sources are independent and already registered to the room. Radio is admitted only for captures in [1.50, 3.50) s in the four radio modes.

1. At 1.50 s the last Lighthouse observation from 1.48 s arrives. The first radio burst has just been measured. Its values are still unavailable.
2. From 1.51 through 1.54 s only the inertial increments arrive when both optical paths are blocked.
3. At 1.55 s the estimator restores the state before 1.50 s, predicts to 1.50 s and applies the distances there. It propagates five more increments and reapplies any later corrections in chronological order. Past displayed points remain unchanged. A packet captured at 3.40 s is the last radio burst in this interval.
4. IR resumes with the capture at 3.50 s received at 3.51 s. The Lighthouse grid next samples at 3.52 s and delivers at 3.54 s. Recovery of observations alone does not certify the current error.

## From force to a wall coordinate

With rotation R from body to room, f is specific force and g = (0, 0, −9.80665) m/s². At rest an upright accelerometer reports roughly +9.81 m/s² along its vertical axis. Each 10 ms interval uses the previous orientation for translation.

```text
a      = R (f − b_a) + g
p_next = p + v Δt + a Δt² / 2
v_next = v + a Δt
R_next = R Exp((ω − b_g) Δt)
tip    = p + R (0, 0.18, 0)
d      = R (0, 1, 0)
hit    = tip + d (10 − tip_y) / d_y
```

The simulated path keeps the forward ray well away from parallel incidence. The wall coordinates are X and Z on Y = 10 m. The display forecast advances the origin by v × 30 ms and rotates with the latest bias-corrected rate for 30 ms. The baseline keeps the current hit. Both are scored against the same future wall point. The 30 ms horizon is an assumption. No measured display latency enters the code.

The [filter](inertial.py) tracks position, velocity, a right rotation error and two three-axis biases. Initial standard deviations for those groups are 8 mm, 35 mm/s, 0.018 rad, 0.055 m/s² and 0.004 rad/s. The two bias walks have standard deviations of 0.004 m/s² and 0.0005 rad/s per square root second. Discrete process covariance includes the position–velocity cross term. Measurement variances are fixed. The correction uses the Joseph covariance update, injects the local rotation error and resets its coordinates.

For each anchor A the expected range is ‖p + R tag − A‖. The Jacobian uses the unit line of sight for position and its product with −R[tag]× for attitude. The nine sequential scalar updates run in anchor order. The gated run discards an update if its squared residual divided by predicted innovation variance exceeds 9. A large residual can have several causes. This test cannot identify a physical obstacle.

## Paired controls

One 4.20 s synthetic trajectory is repeated under 32 noise draws from SeedSequence(6319). The same draw supplies every mode. Both optical streams are available outside the gap. IMU propagation continues in every mode. The arrival control applies **all** delayed observations at receipt throughout the run, including optical observations before the gap.

| Mode | During the gap | Median peak tip error, mm | Trials within 20 mm |
|---|---|---:|---:|
| visible | Both optical streams | 4.08 | 32 |
| ir | IR only | 4.19 | 32 |
| lighthouse | Lighthouse only | 7.95 | 32 |
| inertial | Neither optical stream | 53.11 | 0 |
| ranges | Nine clean ranges per burst | 31.00 | 1 |
| arrival | Same packets, receipt time | 174.78 | 0 |
| biased | N1 and N5 each read 450 mm long | 332.97 | 0 |
| gate | Same corruption with scalar rejection | 35.35 | 3 |

For each draw take the maximum over 200 published states from 1.50 through 3.49 s. Then take the median of the 32 maxima. A pass requires every sampled 3D tip error in the window to be at most 20 mm. Neither sub-tick maxima nor continuous room-wide performance can be inferred. Clean distances reduce the peak in 28 paired draws. The display comparison reverses under persistent range bias. Median peak wall error moves from 193.60 to 40.01 mm with clean ranges and from 182.07 to 222.57 mm with biased ones.

## Reproduce and inspect

Run `OPENBLAS_NUM_THREADS=1 python3 docs/chain.py` from the repository root with NumPy and SciPy, or use [the complete build](reproduce.sh). The script checks the bounded replay against chronological recomputation from the initial state at 1.55, 3.51 and 4.20 s, including both biases and covariance. It checks arrival masks, shared pre-gap errors, finite estimates and the reference wall bounds.

* [CSV](chain.csv) contains the first draw for eight modes, 420 rows each. The time column is publication time in ms. In fresh_mask, bits 1, 2 and 4 denote received IR, Lighthouse and UWB packets. The IMU advances at every row. Rejected counts discarded scalar ranges in the new burst.
* Positions px, py, pz and wall coordinates u, v are in metres. u30, v30 forecast the future hit. dx, dy, dz are the unit pointing vector. Reference columns give the true tip, current and future hits and true direction. fx through fz and wx through wz are the noisy IMU inputs. The five error columns are tip, present wall, held wall, forecast wall (mm) and attitude (degrees).
* [JSON](chain.json) stores the column order, first-draw traces, reference and per-mode summary. Each trials array contains the five peak errors in that order for each draw. Pair by array index. The interactive cursor shows one draw while the table aggregates all 32.

No clock drift, temperature change, shared optical bias, moving anchors, saturation, packet jitter or physical radio propagation is simulated here. The bias injection tests a failure mechanism. [Physical validation](fieldwork.md) still requires independent position, angle and timing measurements.

## Further reading

[Analog Devices on accelerometers](https://www.analog.com/en/resources/glossary/accelerometer.html) · [Vibrating MEMS gyroscope](https://www.analog.com/en/resources/analog-dialogue/articles/imems-angular-rate-sensing-gyroscope.html) · [Solà on local rotation errors](https://arxiv.org/abs/1711.02508)
