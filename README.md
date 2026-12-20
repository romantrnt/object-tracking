[**English**](README.md) | [Русский](README.ru.md) | [简体中文](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=en)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)

Two identical instruments can enter a 10 × 10 m room in either order. Each must work alone, keep its own tip and ray through a crossing and resume without breaking the other stroke. Can the **maximum 3D error of each tip stay within 20 mm** when a person or fabric blocks the view?

[**Open the live lab**](https://romantrnt.github.io/object-tracking/) · [Infrared experiment](https://romantrnt.github.io/object-tracking/#infrared)

[**Replay both outputs**](https://romantrnt.github.io/object-tracking/?lang=en#pair) · [Choose four survey points](https://romantrnt.github.io/object-tracking/?lang=en#fixture) · [Browse the research](https://romantrnt.github.io/object-tracking/research/?lang=en) · [Obsidian vault](https://github.com/romantrnt/object-tracking/tree/research)

**92-page technical report** · [English](dist/Object-Tracking-EN.pdf) · [Русский](dist/Object-Tracking-RU.pdf) · [中文](dist/Object-Tracking-ZH.pdf) · [Reproduction data](docs/peaks.csv) · [Measurement protocol](docs/fieldwork.md)

![Nine mounts and the oriented object in a room](docs/figures/room.png)

The study includes a working Rust/WebAssembly experiment, a proposed sensor layout and a field validation protocol. **No physical performance guarantee has been established.** The paired trials use synthetic motion. Bench, camera, motion sensor and radio records from other studies are scored separately. A single real-world excursion above the limit would fail the requirement.

## Where to start

| Question | Interactive figure | Report | Data and method |
|---|---|---|---|
| What does the IMU feel? | [Inside the sensor](https://romantrnt.github.io/object-tracking/?lang=en#imu) | [49–51](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=49) | [studies.rs](src/studies.rs) |
| Can we move with zero acceleration? | [Three curves](https://romantrnt.github.io/object-tracking/?lang=en#integrate) | [52](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=52) | [chain.md](docs/chain.md) |
| What arrives behind the screen? | [Four streams](https://romantrnt.github.io/object-tracking/?lang=en#chain) | [53–54](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=53) | [chain.csv](docs/chain.csv) |
| When does prediction hurt? | [Wall at +30 ms](https://romantrnt.github.io/object-tracking/?lang=en#display) | [55–56](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=55) | [chain.json](docs/chain.json) |
| Which way does infrared travel? | [Two paths](https://romantrnt.github.io/object-tracking/?lang=en#infrared) | [7](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=7), [28](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=28) | [optical-trials.json](docs/optical-trials.json) |
| Who corrects the position behind the screen? | [Packet timeline](https://romantrnt.github.io/object-tracking/?lang=en#fusion) | [31–33](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=31) | [timing.md](docs/timing.md) |
| When can output resume? | [First six updates](https://romantrnt.github.io/object-tracking/?lang=en#restart) | [39](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=39) | [restart.csv](docs/restart.csv) |
| What do extra viewpoints buy? | [Four rays](https://romantrnt.github.io/object-tracking/?lang=en#rays) | [40–43](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=40) | [comparison.md](docs/comparison.md) |
| When do ranges hurt? | [Biased ranges](https://romantrnt.github.io/object-tracking/?lang=en#nlos) | [44–46](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=44) | [inertial.md](docs/inertial.md) |
| How does time affect the hit? | [Clock offset](https://romantrnt.github.io/object-tracking/?lang=en#skew) | [47](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=47) | [trials.json](docs/trials.json) |
| Can two motions give the same record? | [Two rays](https://romantrnt.github.io/object-tracking/?lang=en#twins) | [57–59](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=57) | [opposite.csv](docs/opposite.csv) |
| Does a stationary tracker return to one point? | [Measured returns](https://romantrnt.github.io/object-tracking/?lang=en#returns) | [60](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=60) | [returns.csv](docs/returns.csv) |
| How old is this pose? | [A pose query](https://romantrnt.github.io/object-tracking/?lang=en#runtime) | [61–62](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=61) | [pose-policy.csv](docs/pose-policy.csv) |
| Can a gate accept the wrong paths? | [Rejection](https://romantrnt.github.io/object-tracking/?lang=en#masking) | [63–64](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=63) | [boundaries.py](docs/boundaries.py) |
| What can we do with the same 50 updates? | [Equal budgets](https://romantrnt.github.io/object-tracking/?lang=en#budgets) | [65–66](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=65) | [budgets.csv](docs/budgets.csv) |
| Can one wearable block help? | [Moving reference](https://romantrnt.github.io/object-tracking/?lang=en#relative) | [67–69](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=67) | [bridge.csv](docs/bridge.csv) |
| Can a good path run backwards? | [Radio path](https://romantrnt.github.io/object-tracking/?lang=en#order) | [70–71](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=70) | [order.csv](docs/order.csv) |
| When do errors escape a veto? | [Reopening](https://romantrnt.github.io/object-tracking/?lang=en#reentry) | [72](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=72) | [reentry.csv](docs/reentry.csv) |
| Does movement transfer to a new link? | [Link change](https://romantrnt.github.io/object-tracking/?lang=en#channel) | [73–74](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=73) | [links-csi.csv](docs/links-csi.csv) |
| Where does Wi-Fi place a target in an empty room? | [Four arrays](https://romantrnt.github.io/object-tracking/?lang=en#prism) | [75–76](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=75) | [prism.csv](docs/prism.csv) |
| What if only one tool returns? | [Crossing and recovery](https://romantrnt.github.io/object-tracking/?lang=en#visits) | [77–81](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=77) | [replay.csv](docs/replay.csv) |
| How far does a registration error travel? | [Room and bench](https://romantrnt.github.io/object-tracking/?lang=en#registration) | [82–84](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=82) | [room_trials.csv](docs/room_trials.csv) |
| Can a camera read two moving labels? | [Exposure and scale](https://romantrnt.github.io/object-tracking/?lang=en#symbols) | [85–88](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=85) | [room_trials.csv](docs/room_trials.csv) |
| What survives two seconds without a view? | [Bias and direction](https://romantrnt.github.io/object-tracking/?lang=en#stationary-noise) | [89–90](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=89) | [room_trials.csv](docs/room_trials.csv) |
| Who made a radio reflection? | [Identity and transfer](https://romantrnt.github.io/object-tracking/?lang=en#echoes) | [91–92](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=91) | [room_trials.csv](docs/room_trials.csv) |

[Citation](CITATION.cff) · [Physical validation protocol](docs/fieldwork.md) · [Methods, data and licences](docs/bounds.md)

## Who owns the stroke at 3.99 s?

The camera sees OT-42 again. Its internal tip estimate is 22.65 mm from the simulated truth. The receiver sees `unavailable` and no coordinates. At 4.00 s a fresh estimate starts a new stroke at 6.62 mm. **OT-17 keeps drawing.** Step forward one frame in the [recording](https://romantrnt.github.io/object-tracking/?lang=en#pair) and compare both messages. The receiver uses measurement history. Only the scorer sees truth.

![Two independent timelines and a new visit](docs/figures/visits.png)

The [tested record](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/wire.py) carries a stable `device_id`, visit, sequence and pose time. Each device has independent validity for centre, attitude, tip, axis and wall. A `predicted` pose can move a preview. Drawing requires a `current` pose, a valid hit and the trigger. A late packet from a closed visit cannot revive an old stroke. The OSC example on pages 15 and 22 maps these states to a renderer.

Across **16 paired versus solo comparisons** the streams match exactly at fixed slots. An ID alone cannot verify a physical binding. In the [swap test](https://romantrnt.github.io/object-tracking/?lang=en#assignment), two corrupted bindings let 66 wrong inputs through per device. The next physical test needs independently identified references, measured radio and camera capacity, a surveyed room and a clock at the display.

### The registration check

A further 20 ms wait after a gap reduced failures from 21 of 61,056 issued results to 0 of 60,160, at the cost of 875 correct results. Shift all survey labels 30 mm together and **60,154 of the same 60,160** miss a limit. The [bench](https://romantrnt.github.io/object-tracking/?lang=en#fixture) lets you refit 120 measured files, with sixteen other points left for scoring. It tests local registration. The two-device trials use simulation.

![The registration check](docs/figures/registration.png)

Follow [device identity](https://romantrnt.github.io/object-tracking/research/?lang=en#map/Device%20identity/1) to the [test log](https://romantrnt.github.io/object-tracking/research/?lang=en#note/86%20Read%20the%20wire), [pose reader](https://romantrnt.github.io/object-tracking/research/?lang=en#file/lab/experiments/paired/wire.py) and [source index](https://romantrnt.github.io/object-tracking/research/?lang=en#note/Sources). The [methods](docs/bounds.md#visits) trace 48 files to the published tables. The [notebooks](https://romantrnt.github.io/object-tracking/research/?lang=en#books) show the saved code and outputs. To rerun Python, play a Rerun recording or open a MuJoCo scene, download the [research branch](https://github.com/romantrnt/object-tracking/tree/research) and open [Start Here](https://romantrnt.github.io/object-tracking/research/?lang=en#note/Start%20Here).

## What happens between two radio bursts?

Push the body, let it coast, then brake. During the middle second the horizontal acceleration is zero and the tip still travels a metre. The IMU measures specific force and angular rate. To recover displacement the estimator needs the previous velocity, attitude and gravity.

![Acceleration, speed and position](docs/figures/integral.png)

In the four-stream experiment the IMU advances every 10 ms. At 1.50 s both optical paths disappear. At 1.55 s the filter receives nine distances measured at 1.50 s. It corrects the earlier state and replays five increments. Step through the trace to see why a late packet still changes the present.

![Capture time vs arrival time](docs/figures/capture.png)

Across **32 paired noise draws** on one synthetic motion, clean ranges lowered the peak tip error in 28 runs. Only **one** stayed within 20 mm throughout the sampled two-second gap. The median peak was 53.11 mm with IMU alone, 31.00 mm with ranges and 174.78 mm when all the same delayed packets were applied at receipt.

The wall is a separate test. A 30 ms forecast reduced the median peak from 193.60 to 40.01 mm with clean ranges. Adding 450 mm to the N1 and N5 ranges reversed the effect, from 182.07 to 222.57 mm. The forecast carries the error in the estimated velocity forward.

![Eight paired conditions](docs/figures/combined.png)

[Replay the packets](https://romantrnt.github.io/object-tracking/?lang=en#chain) · [Method and limits](docs/chain.md) · [Python](docs/chain.py) · [CSV](docs/chain.csv)

## Does a better view help if the observation count stays fixed?

[Compare two sets of four rays](https://romantrnt.github.io/object-tracking/?lang=en#rays) · [Move the ceiling camera](https://romantrnt.github.io/object-tracking/?lang=en#ceiling) · [Inspect the room](https://romantrnt.github.io/object-tracking/?lang=en#survey)

Eight corner positions and one overhead view define a reference layout. A node groups nearby instruments for clarity. Real optical centres and antenna phase centres can differ. The layout gives the estimator a choice of views, with no assumption that nine is optimal.

Across 192 positions and 32 noise realizations, the pooled 95th percentile of point error falls from **12.06 to 7.97 mm** when the estimator selects four of nine views instead of always using the upper four. Both get the same noisy prior. Selection happens before measuring the current bearings. Using all nine reduces P95 to 6.47 mm. These figures describe a single point in open view.

![P95 of reconstruction error in 32 paired trials](docs/figures/four-rays.png)

[Shift the calibration](https://romantrnt.github.io/object-tracking/?lang=en#calibration) of all nine cameras by 30 mm. The rays still agree just as well, yet all 6,144 position estimates exceed 20 mm. An independent reference can expose this failure.

![Effect of shifting a single camera and the entire reference frame](docs/figures/bias.png)

## When does radio help?

[Disable any combination of four inputs](https://romantrnt.github.io/object-tracking/?lang=en#compare) · [Change the start of the gap](https://romantrnt.github.io/object-tracking/?lang=en#phases) · [Inspect recovery](https://romantrnt.github.io/object-tracking/?lang=en#restart)

In the fixed-gain timing model a radio position fix can arrive after a short gap is almost over. Across 33 start times, radio lowers peak tip error in 2 cases at 250 ms and all 33 at 2 s. The output timer still follows optical age. The same trajectory underlies every start time.

![Five gap durations at 33 different phases](docs/figures/phase-study.png)

A [separate inertial filter](https://romantrnt.github.io/object-tracking/?lang=en#eskf) takes individual ranges. With two seconds of optical loss, clean ranges lower the median peak from **59.27 to 35.16 mm**. Only one of 32 runs with clean ranges stays inside 20 mm throughout the gap. Biasing two ranges by 450 mm raises the median peak to 314.02 mm. A three-sigma residual test brings it down to 39.48 mm on the same input.

![Peak tip errors for six treatments of the range data](docs/figures/range-test.png)

[Compare biased ranges](https://romantrnt.github.io/object-tracking/?lang=en#nlos) · [Check covariance](https://romantrnt.github.io/object-tracking/?lang=en#consistency) · [Shift the clock](https://romantrnt.github.io/object-tracking/?lang=en#skew) · [Methods and raw data](docs/comparison.md)

## Two motions leave the same record

A radio tag moves on a straight line. The body can rotate around it in either direction. Choose opposite gyro biases and an admissible initial velocity in each case. All nine ranges and all six IMU channels agree. Which mark belongs on the wall?

![Same tag path, opposite turns and the growing separation on a wall](docs/figures/opposite.png)

*With an 80 mm offset and opposite yaw rates of 0.5°/s, two seconds separate the tips by 9.08 mm and the hits by 174.55 mm. The left sketch expands the horizontal scale. [Change the motion](https://romantrnt.github.io/object-tracking/?lang=en#twins) · [Check the assumptions](docs/bounds.md#twins).*

[Eight image points](https://romantrnt.github.io/object-tracking/?lang=en#centroids) show how another viewpoint changes depth precision. A common 30 mm shift in camera locations still passes every image check on the N3 + N4 pair. All 601 reconstructed tips then miss the limit. Monitor an independent point in the room.

## What returns after an interruption?

A low jitter reading during a hold says little about the next hold. Suppose the instrument stays still between occlusions. How small could a ball enclosing all returned positions be, even if we could choose its centre after the test?

![Minimum radius covering k stationary returns in two public records](docs/figures/stationary.png)

*Measured data. [K. Rijnieks](https://doi.org/10.5281/zenodo.23338806) recorded ten individual readings. [Niehorster, Li and Lappe](https://doi.org/10.5281/zenodo.569884) recorded 20 holds of 180 frames. We averaged each hold and centred each series separately. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Data and derivation](docs/bounds.md#returns).*

[Try a 20 mm radius](https://romantrnt.github.io/object-tracking/?lang=en#returns). At most three of ten single readings fit. The other record fits sixteen of twenty means. The protocols and instruments differ. Both sampled after waiting several seconds. A [valid runtime pose](https://romantrnt.github.io/object-tracking/?lang=en#runtime) can also lack the timestamp of the last optical fix. Check [what happens if successive reports share an error](https://romantrnt.github.io/object-tracking/?lang=en#dependence).

## Fifty corrections in two seconds

Keep the IMU trace and all 50 pose errors fixed in 64 paired simulations. When both optical streams go dark together for one second, 37 trajectories stay within 20 mm at every sampled instant. Move one stream into that second and all 64 pass. A single 25 Hz stream without a gap also passes all 64.

![Median tip error and observation times for two schedules with the same noise](docs/figures/schedules.png)

*The ticks mark capture times. [Move the observations](https://romantrnt.github.io/object-tracking/?lang=en#budgets) · [Count missing time](https://romantrnt.github.io/object-tracking/?lang=en#availability) · [Reproduce](docs/bounds.md#budgets).*

An 80 ms age limit during the shared loss keeps every released point within tolerance while withholding 930 ms per run. Radio has its own failure modes. [Move the prior](https://romantrnt.github.io/object-tracking/?lang=en#masking) until four clean ranges are rejected, or [close a loop of radio differences](https://romantrnt.github.io/object-tracking/?lang=en#closure) at the wrong position.

## Does one block on the body help?

The primary design tracks the object from the room. A single wearable block can give relative position and direction. To put them on a wall we also need the block’s pose relative to the room or the surface. No headset is assumed.

![Room, local and combined observations from a moving reference](docs/figures/reference.png)

*In a two-second optical gap with radio, a simulated attitude update via a visible block reduces median peak direction error from 0.200° to 0.173°. The tip still misses 20 mm in 58 of 64 runs. A full pose via that block reaches 7.78 mm median peak tip error. A surviving direct view reaches 5.59 mm. [Move the reference](https://romantrnt.github.io/object-tracking/?lang=en#relative) · [Compare inputs](https://romantrnt.github.io/object-tracking/?lang=en#bridge) · [Lose both views](https://romantrnt.github.io/object-tracking/?lang=en#coast) · [Assumptions and sources](docs/bounds.md#relative).*

## Can a stroke run backwards?

Reverse 1,664 positions from an open UWB recording. Distance to the nearest point on the reference path still gives **14.63 mm at P90**. Compare at the same elapsed time instead and P90 jumps from 16.35 to 340.15 mm. The reference can be close in space and several seconds away.

![Two orders on the same UWB path with the reference at 20.102 s](docs/figures/order.png)

*Adapted from [Cao & Dhekne, example 2](https://doi.org/10.5281/zenodo.11496545), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both views keep the archived alignment. [Move the clock](https://romantrnt.github.io/object-tracking/?lang=en#order) · [Hide packets](https://romantrnt.github.io/object-tracking/?lang=en#winding) · [Method](docs/bounds.md#order).*

## When is it safe to resume?

In the [delayed synthetic replay](https://romantrnt.github.io/object-tracking/?lang=en#reentry) two ranges read 450 mm too long. Check the estimated tip RMS and optical age before drawing. An ideal blackout signal then removes 224 correct outputs but misses **all 88 failures**. They come after the view clears. Checking the ranges first removes all 88 in this case without reducing coverage. The slower trajectory develops a second burst even after five good answers. [Inspect the 32 draws](docs/bounds.md#reentry).

![Emitted violations from 50 ms before reopening to 400 ms after](docs/figures/after.png)

## What can Wi-Fi see?

A [change of antenna](https://romantrnt.github.io/object-tracking/?lang=en#channel) can turn an empty office into an alarm. In [another recording](https://romantrnt.github.io/object-tracking/?lang=en#schedule) elapsed time alone identifies 826 of 826 labelled seconds. The repeated activity schedule is enough. Test against these controls before using movement as a signal to pause a stroke.

![The worst planar fix and the two empirical error distributions](docs/figures/prism.png)

*Four synchronized arrays locate a walking person with **775 mm P95** against mean position in each group. The same estimates give 822 mm against the final position. A separate forced search returns a point in every one of 2,605 empty seconds. Adapted from [Euchner et al.](https://doi.org/10.18419/DARUS-4973), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Compare clocks](https://romantrnt.github.io/object-tracking/?lang=en#prism) · [Test an empty room](https://romantrnt.github.io/object-tracking/?lang=en#quiet) · [Data and scoring](docs/bounds.md#prism).*

These recordings have no paired optical blackout, handheld tip or beam reference. Keep Wi-Fi outside the pose estimator pending a synchronized test of its added value.

## The first 98 milliseconds behind a screen

[Before loss](https://romantrnt.github.io/object-tracking/?lang=en&moment=before#fusion) · [Skipped packet](https://romantrnt.github.io/object-tracking/?lang=en&moment=skip#fusion) · [First correction](https://romantrnt.github.io/object-tracking/?lang=en&moment=radio#fusion) · [Long gap](https://romantrnt.github.io/object-tracking/?lang=en&moment=late#fusion) · [Optical return](https://romantrnt.github.io/object-tracking/?lang=en&moment=back#fusion)

![Packets received on four different clocks](docs/figures/packets.png)

Each mark is a delivery. Solid marks indicate use on arrival. The shaded interval starts when both optical paths are lost at 4.000 s. The last camera observation was captured at 3.992 s. Lighthouse delivers its last pre-loss reading at 4.002 s, but its capture time was 3.990 s. Earlier observations are inserted into history and the subsequent motion is replayed.

| Model input | Rate | Interval | Delivery delay | What changes |
|---|---:|---:|---:|---|
| IMU increments | 500 Hz | 2 ms | 0 ms | Propagate velocity, position and rotation |
| LED array → cameras | 125 Hz | 8 ms | 8 ms | Correct position, velocity and rotation |
| Lighthouse → Tundra | 100 Hz | 10 ms | 12 ms | Correct position, velocity and rotation |
| UWB position | 20 Hz | 50 ms | 48 ms | Correct individual position axes |

At **4.048 s**, the radio fix from 4.000 s is skipped. Optical age was only 8 ms at capture. At **4.098 s**, the 4.050 s fix passes the 24 ms age test and all three residual checks. It changes the earlier position by (−5.8, −1.4, +4.2) mm. Replaying 24 steps recovers a present estimate. The output remains paused because the last optical measurement is now 106 ms old.

![Tip error with and without radio during the same optical outage](docs/figures/radio-effect.png)

The initial correction **increases** tip error by 0.4 mm. By 5.748 s, radio reduces it by roughly 211 mm. At 6.008 s the first post-gap camera update reaches the estimator. This is a deterministic stress test. Real-world signal propagation and timing jitter require a separate bench test.

The live plot lets you change the radio rate from **5 to 100 Hz** independently of **0 to 200 ms** delivery delay. Open a bookmarked frame, then change the sliders. If paused on a radio packet, changing its delay follows the same measurement to its new delivery time. Use **Reset** for an uninterrupted loop. **Auto** displays the two optical directions and switches to schematic radio links during optical loss. Selecting a display layer never disables a sensor.

[239 radio deliveries](docs/radio.csv) · [12 rate and latency trials](docs/rates.json) · [How to inspect the trace](docs/timing.md) · [Rust implementation](src/lib.rs)

## From the body to the room

[Cross-section](https://romantrnt.github.io/object-tracking/?lang=en#body) · [Move the grip](https://romantrnt.github.io/object-tracking/?lang=en#grip) · [Compare heights](https://romantrnt.github.io/object-tracking/?lang=en#layouts) · [Data](docs/layouts.json)

![Rigid core, optical windows and working tip](docs/figures/body.png)

What if the body turns while the tip rests in a fixed socket? The reconstructed point P should remain there. A small arc can indicate an incorrect offset or a marker shifting as the shell flexes. Repeat with different grip pressures to distinguish these effects.

![Unwrapped surface, four and eight emitters](docs/figures/grip.png)

The shaded grip covers 2–38% of the length around the entire circumference. Two of four LEDs or four of eight remain exposed. Two known 3D points leave roll about their connecting line unresolved. An exposed LED may still be hidden from individual cameras.

![Station visibility at 1.5 m](docs/figures/stations.png)

At 1.5 m, 24 of 1,600 sample centres fall inside the screen. A diagonal pair leaves two clear paths at **545 of 1,576** exterior points. Four stations yield at least two at **1,576 of 1,576**. At 2.5 m both layouts clear the screen. This isolates geometric redundancy. Range, incidence angle and accuracy require separate tests.

## Try the experiment

Download the repository and open [dist/index.html](dist/index.html) locally. It runs offline in a modern browser with WebAssembly. The PDF button follows the selected edition. One flag cycles through English, Russian and Chinese and the moon switches display modes.

1. Rotate the room by dragging. The small diamond marks the true working tip. Zoom with the wheel. Pause with Space, scrub the timeline or advance 20 ms.
2. Choose **Hide for 2 s**. Both optical channels stop sending fresh observations between 4 and 6 seconds. Compare the moving estimate with the true position. The visible trace stops after a deliberately chosen 80 ms without optical data.
3. Toggle UWB as well. Keep the radio delay at 48 ms to reproduce the comparison below. The CSV export includes every 2 ms sample, including times when display is inhibited.
4. In **One active end**, change roll. The side mark moves, while the ray stays put. Change yaw by 180° and the target wall is now behind the object.
5. Explore delayed measurements, projection, extrapolation and stroke reconstruction in the remaining experiments.

### Find an instrument

Select a label in Orbit, Plan or Coverage. **Mount** lists the sensors assigned to a node. Green indicates which inputs are usable at this instant. Disabling a node changes the available observations while preserving its nominal configuration.

| Mark | Part | Geometry and comparison conditions |
|---|---|---|
| IR | Synchronized infrared camera | Two views for triangulation, three or four to study occlusion, nine in the full model |
| U | Ultra-wideband anchor | Nine positions measured in one reference frame |
| L | Valve Lighthouse | Two 2.0 stations at N1 and N3 compared with four at N1–N4 |
| D* | Optional depth unit | One overhead view at N9 (e.g. Orbbec Femto Mega), four low views at N5–N8, or both |
| S | Active marker sync transmitter | N9 in a system requiring a separate synchronization signal |

The reference body carries one Tundra, an asymmetric array of IR emitters, a timestamped IMU and a UWB tag. Four trackers allow two separate experiments. On one body they test agreement after alignment. On four objects they test simultaneous tracking. A shared obstruction can affect all four. LiDAR surveys the stationary surface. Each device requires its own calibrated transform, even at a shared node.

### Reproduce the visibility plates

![Three horizontal slices of the room behind the same screen](docs/figures/coverage.png)

Under **Scene**, choose **Manual** and **Screen**, then open **Coverage**. Set the tip height to 0.65, 1.50 or 2.50 m. Place a point by tapping the map. Move the screen or turn off individual nodes under **Signals**. A red cross marks the first optical intersection. The room test in [src/room.rs](src/room.rs) is shared by the figure generator and the browser.

The printed maps sample 40 × 40 cells at each height. With a screen 6 m wide and 2.4 m high centred at (5, 3.4), the 1.5 m slice contains 558 exterior cells with fewer than six unobstructed sightlines. Twenty-four cell centres lie inside the material. The model does not measure field of view, marker-facing constraints, multipath or triangulation quality. Two clear views enable the synthetic IR stream, one clear upper mount enables Lighthouse, and four powered anchors enable UWB.

### Share a failure frame

Pause or select **XYZ peak** or **Plane peak**. **Copy scene** saves a URL that restores the frame, camera, mask, obstacle, controller pose, language, playback speed and sensor settings. It opens paused. The link contains numeric simulation parameters only. No device data is uploaded.

The CSV has 6,001 data rows at 2 ms intervals. Positions are in metres and angles in radians. The loss mask uses IR = 1, Lighthouse = 2, UWB = 4, IMU = 8. The powered and line-of-sight masks use bit 0 for N1 through bit 8 for N9. A clear line does not guarantee a usable optical measurement. Compare the age_ok and wall_output columns to distinguish the optical age gate from a valid wall intersection.

## Three points and one direction

![Single active end, centre and wall hit](docs/figures/axis.png)

| Quantity | Meaning | How to check it |
|---|---|---|
| $C$ | Position of the rigid body frame in metres | Independent measurement of a fixture |
| $q$ | Unit quaternion in xyzw order | Known angular poses, including roll |
| $P$ | Active tip in world coordinates | Pivot the object around a fixed tip |
| $d$ | Unit pointing vector | Sight two known targets at different depths |
| $H$ | First valid surface hit | Compare against a surveyed grid on the wall |

The body frame points along local positive Y. The room uses positive Z up. A fixed offset $r$ and a rotation $R(q)$ give the working point and direction.

$$P=C+R(q)r,\qquad d=R(q)(0,1,0)^T$$

For a wall through $A$ with normal $n$, intersect the **forward half-ray** with the plane.

$$H=P+\lambda d,\qquad \lambda=\frac{n\cdot(A-P)}{n\cdot d}$$

Reject a near-zero denominator, nonpositive distance and hits outside the surface. With a triangle mesh, choose the nearest forward hit. The opposite end of the controller never emits a ray. The [Rust implementation](src/lib.rs) uses an on-axis tip and a bounded wall at Y = 10 m. Its quaternion convention for column vectors is $R_z(-yaw) R_x(pitch) R_y(roll)$.

At 5 m, a 1° pointing error displaces the hit by 87.3 mm at normal incidence. The allowed rotation for a full 20 mm angular budget would be about 0.229°. Translation, timing and projector calibration still consume part of the same budget. Moving at 2 m/s introduces another 10 mm per 5 ms of timing error.

## Room geometry and sensor placement

Coordinates in metres describe a room with an assumed ceiling height of 3 m. The simulation tests each line of sight against a movable 3D obstacle. In a physical experiment the measured optical centres and antenna positions replace these nominal coordinates.

| Mounts | XY in order | Z | Candidate equipment |
|---|---|---:|---|
| N1–N4 | (0.6, 0.6), (9.4, 0.6), (9.4, 9.4), (0.6, 9.4) | 2.75 | IR camera, UWB anchor, SteamVR base station 2.0 |
| N5–N8 | Same order | 0.65 | IR camera, UWB anchor, optional RGB-D |
| N9 | (5, 5) | 2.90 | Downward IR camera, UWB anchor, provision for RGB-D and marker sync |

Low sensors are vulnerable to impact. Vibration can change a calibrated pose and nearby metal can affect an antenna. A physical comparison therefore includes protected, vibration-isolated mounts, measured optical centres and antenna clearance. Coverage tests span the full height range, edges and corners, with several grips and occluders.

### Two optical paths at the same mount

![Opposite optical paths](docs/figures/optics.png)

* **Station to object.** [Valve](https://www.valvesoftware.com/en/index/base-stations) emits sweeping beams. [Tundra](https://tundra-labs.github.io/tundra-tracker-docs/tracker_hardware/) detects their passage on the moving body. The [base station generation and range](https://business.vive.com/ca/support/vive-pro/faq/considerations-to-make-when-installing-more-than-two-base-stations.html) constrain which station layouts are feasible.
* **Object to cameras.** An asymmetric array of active IR LEDs is observed from synchronized views. Two reference examples are [OptiTrack's active marker guide](https://docs.optitrack.com/virtual-reality/active-marker-tracking) and [PrimeX 22 specifications](https://www.optitrack.com/cameras/primex-22/specs). A controlled comparison isolates compatibility, optical interference and timing by switching each emitter group on separately.

The [Meta controller reference](https://developers.meta.com/vr/design/controllers-technology/) describes headset cameras observing IR LEDs on a moving controller. Here the cameras are fixed to the room. We implement the published optical principle with a dedicated marker set. No Meta or Valve firmware has been reverse engineered, and the demo has no direct device connection.

At N1–N4, green solid arrows run **from each Lighthouse to Tundra**. Blue dashed arrows run **from the LED array to all nine IR cameras**. These are separate measurements. There is no optical handshake between them. UWB is purple, optional depth is ochre, and marker sync is teal. Signal directions and motion in the drawings are schematic.

![Separate optical channels and simulated shielding trials](docs/figures/shielding.png)

Use **Auto**, **Valve → Tundra**, **LED → IR** or **UWB** to filter the drawing. These switches do not change the estimates. The [cover controls](https://romantrnt.github.io/object-tracking/#infrared) affect the full run. The timed input freezes under **Signals** affect just the selected interval. The [four trial records](docs/optical-trials.json) start with a known pose and are regenerated by the same WASM as the web application. The 80 ms output gate accepts the first 41 samples, including time zero, when both channels are covered.

| Synchronization base | Active LED assembly | Example integrated marker |
|:--:|:--:|:--:|
| <img src="https://content.gitbook.com/content/WkNF2QVM5V7MzRdzoXmL/blobs/AApibATlarkJfBTwt8aa/image.png" alt="OptiTrack synchronization base" width="175"> | <img src="https://content.gitbook.com/content/WkNF2QVM5V7MzRdzoXmL/blobs/swzDq0j55RAGwHV5hj22/image.png" alt="Active LED tag with wire harness" width="175"> | <img src="https://content.gitbook.com/content/WkNF2QVM5V7MzRdzoXmL/blobs/PhI4MFxwnACCpD9GIzYa/image.png" alt="Active puck" width="175"> |

Component photos are linked from [OptiTrack documentation](https://docs.optitrack.com/virtual-reality/active-marker-tracking). These are manufacturer examples. The room and all explanatory diagrams are original illustrations.

### What survives occlusion?

![Colour features, depth map and a surveyed mesh](docs/figures/depth.png)

Colour and depth help locate visible features. [Orbbec Femto Mega](https://www.orbbec.com/products/tof-camera/femto-mega/) sees the surface that returns light. Survey static walls separately and explicitly test [interference among depth cameras](https://doc.orbbec.com/documentation/Orbbec%20Femto%20Mega%20Documentation/Synchronize%20Multiple%20Femto%20Mega%20Devices). The two optical paths share the same line-of-sight failure mode.

![Time of flight and near-field coils](docs/figures/radio.png)

A UWB tag exchanges timed signals with anchors. Bodies and indirect paths can bias the range. Compare [DW3110 ranging specifications](https://www.qorvo.com/products/p/DW3110) with [UTrack3D](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf), which investigates phase-based relative tracking. A near-field magnetic system such as [G4](https://polhemus.com/all-trackers/g4) deserves a separate test in a smaller volume, especially near metal structures.

## Time alignment and replay

![Multi-rate sensor timeline](docs/figures/clocks.png)

A timestamp describes when an observation was made. Track arrival time separately. Map the device clock to a monotonic host clock, accounting for skew. Triangulation needs simultaneous camera observations. Fusion can accept asynchronous measurements. See [NatNet latency measurements](https://docs.optitrack.com/v3.1/developer-tools/natnet-sdk/latency-measurements) and [PX4's delayed fusion horizon](https://docs.px4.io/v1.16/en/advanced_config/tuning_the_ecl_ekf).

![Correction at the past timestamp and replay to the present](docs/figures/replay.png)

The position estimate at 20 ms was 20 mm. At 40 ms it is 40 mm. A late observation for the earlier instant reads 23 mm. With half weight and unchanged subsequent displacement, the updated present is 41.5 mm. Previously displayed frames remain unchanged. A full filter may update velocity and biases as well.

![Observation uncertainty](docs/figures/fusion.png)

The timing experiment uses fixed gains, a synthetic IMU and delayed replay. The [range experiment](docs/inertial.md) uses an error-state Kalman filter with synchronized inputs. Camera estimates and an already fused SteamVR pose can be correlated. Counting them as independent votes would lead to unjustified confidence.

## Reading the published evidence

| Phase tracking on a compact rig | Relative tracking with moving nodes |
|---|---|
| ![Phase receivers around a moving point](docs/evidence/utrack.png) | ![Three inter-node distances](docs/evidence/mobile.png) |
| [Cao, Dhekne & Ammar, UTrack3D](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf), Table 3 | [Armani & Holz, relative positioning](https://arxiv.org/abs/2409.12505), Table I |

The two papers answer different questions. One studies phase-based trajectory tracking. The other estimates relative position within a moving group. Neither establishes a worst-case room-frame tip error for this design. Pages 25–26 reproduce selected figures for discussion. [Image sources and credits](docs/evidence/README.md).

## Reproducible failure study

![Estimated position and wall error during a simulated two-second optical blackout](docs/figures/error.png)

The shaded interval removes fresh samples from both optical systems. The reference trajectory remains known to the evaluator. The plane error continues to be calculated even after the visible trace is disabled.

| Disabled inputs, 4–6 s | Mask | Peak tip error | Peak plane error |
|---|---:|---:|---:|
| None | 0 | 5.2 mm | 11.2 mm |
| IR cameras | 1 | 10.1 mm | 21.9 mm |
| Lighthouse | 2 | 5.7 mm | 12.7 mm |
| Both optical paths | 3 | 330.9 mm | 658.0 mm |
| Both optical paths and UWB | 7 | 605.9 mm | 1001.2 mm |
| All inputs | 15 | 1231.5 mm | 6008.1 mm |

These maxima cover 6,001 samples over 12 s. The example illustrates a distinction between a tip tolerance and a wall tolerance. Suppressing stale points leaves a gap. It cannot guarantee the first point after the gap is correct. The simulated radio stream consists of position fixes. There is no physical propagation model. Fixed error patterns, initial state and gains are defined in [src/lib.rs](src/lib.rs).

### The first point after a gap

[Freeze at 6.008 s](https://romantrnt.github.io/object-tracking/?lang=en&case=blackout&focus=return) · [Replay without UWB](https://romantrnt.github.io/object-tracking/?lang=en&case=inertial) · [Inspect all event times](docs/events.json)

![Two milliseconds between successive estimates near optical recovery](docs/figures/recovery.png)

The worst internal plane error, **658.0 mm**, occurs while output is suppressed. At 6.008 s the first admitted point still misses the wall target by **192.9 mm**. By 6.016 s the tip error has fallen to 11.6 mm but the wall error remains 26.3 mm. The stable interval begins here, verified retrospectively across 51 samples spanning 100 ms. Its detection requires a known reference trajectory.

For short gaps, compare 100 ms and 250 ms in [Results](https://romantrnt.github.io/object-tracking/?lang=en#results). One fails continuity alone. The other also fails the tip limit. The duration sweep holds trajectory, onset, gains and error patterns fixed. Each time index in the [event file](docs/events.json) represents 2 ms. A value of −1 denotes an event that never occurred. The same [analysis code](web/measure.mjs) serves the browser and the reproducible report.

## Rendering and validation

![Data flow into TouchDesigner](docs/figures/pipeline.png)

The [report](dist/Object-Tracking-EN.pdf) specifies a proposed OSC mapping on pages 15 and 22. Track visits, sequence numbers, current or predicted status and expiry by physical device ID. See the [OSC In CHOP reference](https://docs.derivative.ca/OSC_In_CHOP). This repository implements the simulation and analysis tools. Connecting physical devices and their SDKs is a separate integration step.

![Filtering and curve reconstruction](docs/figures/curve.png)

Separate pose estimation, display-time extrapolation and curve interpolation. The drawing pad adapts the low-pass cutoff to speed using the [One Euro Filter](https://gery.casiez.net/1euro/) principle and converts successive samples to cubic segments. A visually smooth curve cannot establish tracking accuracy.

![Tip pivot calibration and sighting](docs/figures/calibration.png)

Record every expected time slot, including invalid ones. Use a reference that remains available behind a screen. See the [field procedure](docs/fieldwork.md), [CSV template](docs/observations.csv) and [measurement analysis](docs/analysis.py).

## Build and reproduce

Keep [index.html](dist/index.html) and [lab.html](dist/lab.html) together to use the study and its embedded experiments offline. Open the second file by itself for the two-device replay and the registration solver. To rebuild the pages, install Rust with the WebAssembly target and Python 3. The full report pipeline also needs Node.js and the Python packages listed in the repository.

```sh
rustup target add wasm32-unknown-unknown
cargo test --locked
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

The [research reader](catalog/README.md) builds separately from a pinned public Git tree. Build it before serving the local `/research/` route. The notes remain in the Obsidian vault.

For all simulations, reports and figure exports, run the following from the repository root.

```sh
python3 -m pip install -r docs/requirements.txt
sh docs/reproduce.sh
```

| Path | Purpose |
|---|---|
| [src/lib.rs](src/lib.rs) | Geometry, inertial propagation, replay, filters and unit tests |
| [web](web) | Canvas diagrams, translations, playback and input handling |
| [build.py](build.py) | Embeds Rust WASM and fonts into the HTML |
| [docs/experiment.mjs](docs/experiment.mjs) | Runs the same WASM core under Node |
| [docs/report.py](docs/report.py) | Typesets all three editions using vector graphics |
| [docs/bounds.md](docs/bounds.md) | Reproduce observation, coverage, moving-reference and radio tests |
| [evidence.py](evidence.py) | Build the interactive figures with the same sources as the printed report |
| [docs/room_trials.py](docs/room_trials.py) | Check the replay, tables, coverage counts and source hashes |
| [replay.py](replay.py) | Build `lab.html` with the complete packet streams and registration solver |
| [sources.json](sources.json) | Primary references linked in the web application |
| [FONT-LICENSE.txt](FONT-LICENSE.txt) | Computer Modern Unicode attribution and OFL terms |

The Chinese edition uses a subset of Noto Serif SC. See [OFL terms](fonts/NotoSerifSC-OFL.txt). For publishing on a static host, use the contents of `dist/`. The `gh-pages` branch serves `index.html`, `lab.html` and three reports from its root. The source and figure generator live on `main`.

The explanatory format draws on [3Blue1Brown's introductory neural networks lesson](https://www.3blue1brown.com/lessons/neural-networks/). The diagrams here describe a different physical system.
