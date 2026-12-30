[**English**](README.md) | [Русский](README.ru.md) | [简体中文](README.zh-CN.md)

<img src="docs/figures/mark.png" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=en)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)

Two instruments, one room, a person in the way. This study asks whether each tool can keep its own tip, ray and stroke when the optical view disappears — and what evidence would justify a **20 mm maximum 3D tip-error limit**.

[**Open the live lab**](https://romantrnt.github.io/object-tracking/?lang=en) · [Read the 92-page study](dist/Object-Tracking-EN.pdf) · [Research map and notebooks](https://romantrnt.github.io/object-tracking/research/?lang=en)

![Room geometry](docs/figures/room.png)

*Proposed room geometry: nine observation nodes and an oriented tool. This is a reference layout, not a validated hardware installation.*

<a name="first-look"></a>

## Start with one missing point

Open [the two-device replay](https://romantrnt.github.io/object-tracking/?lang=en#pair) at **3.99 s**. OT-17 keeps drawing. OT-42 has no usable tip, so its outgoing message contains no tip coordinates. Advance one frame: OT-42 starts a new stroke at 4.00 s.

Open the two messages below the scene. The device ID, visit, timestamp and validity belong to each instrument independently. A smoother-looking trace cannot make a missing or stale pose valid.

![Two devices keep separate timelines through interruption and return](docs/figures/visits.png)

[Replay and inspect messages](https://romantrnt.github.io/object-tracking/?lang=en#pair) · [Try four registration points](https://romantrnt.github.io/object-tracking/?lang=en#fixture)

<a name="measurement-path"></a>

## Follow a measurement through time

An IMU advances the estimated state between optical and radio updates. An update measured earlier must correct that earlier state before the intervening motion is replayed. The pose used for a projected wall hit also has to account for display time.

![The difference between measurement time and packet arrival](docs/figures/capture.png)

The repository separates **estimation**, **permission to emit a point** and **projection onto a wall**. Each can fail differently. Only the evaluator sees the reference motion; the receiver decides from measurement history.

[Scrub the four streams](https://romantrnt.github.io/object-tracking/?lang=en#chain) · [Read the timing method](docs/timing.md) · [Inspect the Rust model](src/lib.rs)

<a name="evidence"></a>

## What the experiments establish

| Experiment | Observed result | Boundary of the claim |
|---|---|---|
| Two-device replay | 16 paired-versus-solo comparisons match at fixed output slots. | Synthetic motion; an ID alone does not prove physical identity. |
| Two-second optical loss, baseline fixture | Peak tip error **330.9 mm**; peak wall error **658.0 mm**. | 6,001 samples over 12 s. Suppressed output still counts as a gap. |
| Four streams, 32 paired noise draws | Clean ranges reduce median peak tip error from **53.11 to 31.00 mm**. Only one run stays within 20 mm throughout the gap. | One prescribed synthetic motion, not a room-wide guarantee. |

The proposed system has **no established physical performance guarantee**. Open bench, optical, IMU and radio recordings are analysed separately. A single real-world excursion above the stated maximum would fail the requirement.

The [full study guide](docs/STUDY.md) keeps every worked experiment, figure and numerical result. Its reading index links each question to the relevant PDF pages, code and data. Start with [measurement conditions and licences](docs/bounds.md), [the field protocol](docs/fieldwork.md) or the [CSV template](docs/observations.csv).

<a name="where-to-start"></a>

## Choose the next question

| If you want to know… | Go to… |
|---|---|
| Why a delayed range still changes the present | [Four-stream experiment](https://romantrnt.github.io/object-tracking/?lang=en#chain) · [method and data](docs/chain.md) |
| Whether more views improve the same observation budget | [Four rays](https://romantrnt.github.io/object-tracking/?lang=en#rays) · [controlled comparison](docs/comparison.md) |
| What happens when calibration is consistently wrong | [Registration solver](https://romantrnt.github.io/object-tracking/?lang=en#fixture) · [120 measured files and held-out points](docs/room_trials.py) |
| How to trace a claim back to a saved run | [Research reader](https://romantrnt.github.io/object-tracking/research/?lang=en) · [Obsidian branch](https://github.com/romantrnt/object-tracking/tree/research) |

The reader displays saved notebook results; it does not run Python in the browser. [Reader build and navigation](catalog/README.md).

<a name="build-and-reproduce"></a>

## Reproduce it locally

For the browser study, install Rust with the WebAssembly target and Python 3. Run from the repository root:

```sh
rustup target add wasm32-unknown-unknown
cargo test --locked
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Serve `dist/` and open the printed local URL. Keep `index.html` and `lab.html` together. The research reader is a [separate build](catalog/README.md#build-the-reader). To regenerate the numerical studies, figures and all three reports, install [the pinned Python dependencies](docs/requirements.txt) and run `sh docs/reproduce.sh`; that pipeline also needs Node.js.

[Full study guide](docs/STUDY.md) · [Citation](CITATION.cff) · [Sources](sources.json) · [Fonts and material terms](docs/bounds.md)

<details>
<summary>Complete reference index</summary>

<a name="who-owns-the-stroke-at-399-s"></a>
[Who owns the stroke at 3.99 s?](docs/STUDY.md#who-owns-the-stroke-at-399-s)

<a name="the-registration-check"></a>
[The registration check](docs/STUDY.md#the-registration-check)

<a name="what-happens-between-two-radio-bursts"></a>
[What happens between two radio bursts?](docs/STUDY.md#what-happens-between-two-radio-bursts)

<a name="does-a-better-view-help-if-the-observation-count-stays-fixed"></a>
[Does a better view help if the observation count stays fixed?](docs/STUDY.md#does-a-better-view-help-if-the-observation-count-stays-fixed)

<a name="when-does-radio-help"></a>
[When does radio help?](docs/STUDY.md#when-does-radio-help)

<a name="two-motions-leave-the-same-record"></a>
[Two motions leave the same record](docs/STUDY.md#two-motions-leave-the-same-record)

<a name="what-returns-after-an-interruption"></a>
[What returns after an interruption?](docs/STUDY.md#what-returns-after-an-interruption)

<a name="fifty-corrections-in-two-seconds"></a>
[Fifty corrections in two seconds](docs/STUDY.md#fifty-corrections-in-two-seconds)

<a name="does-one-block-on-the-body-help"></a>
[Does one block on the body help?](docs/STUDY.md#does-one-block-on-the-body-help)

<a name="can-a-stroke-run-backwards"></a>
[Can a stroke run backwards?](docs/STUDY.md#can-a-stroke-run-backwards)

<a name="when-is-it-safe-to-resume"></a>
[When is it safe to resume?](docs/STUDY.md#when-is-it-safe-to-resume)

<a name="what-can-wi-fi-see"></a>
[What can Wi-Fi see?](docs/STUDY.md#what-can-wi-fi-see)

<a name="the-first-98-milliseconds-behind-a-screen"></a>
[The first 98 milliseconds behind a screen](docs/STUDY.md#the-first-98-milliseconds-behind-a-screen)

<a name="from-the-body-to-the-room"></a>
[From the body to the room](docs/STUDY.md#from-the-body-to-the-room)

<a name="try-the-experiment"></a>
[Try the experiment](docs/STUDY.md#try-the-experiment)

<a name="find-an-instrument"></a>
[Find an instrument](docs/STUDY.md#find-an-instrument)

<a name="reproduce-the-visibility-plates"></a>
[Reproduce the visibility plates](docs/STUDY.md#reproduce-the-visibility-plates)

<a name="share-a-failure-frame"></a>
[Share a failure frame](docs/STUDY.md#share-a-failure-frame)

<a name="three-points-and-one-direction"></a>
[Three points and one direction](docs/STUDY.md#three-points-and-one-direction)

<a name="room-geometry-and-sensor-placement"></a>
[Room geometry and sensor placement](docs/STUDY.md#room-geometry-and-sensor-placement)

<a name="two-optical-paths-at-the-same-mount"></a>
[Two optical paths at the same mount](docs/STUDY.md#two-optical-paths-at-the-same-mount)

<a name="what-survives-occlusion"></a>
[What survives occlusion?](docs/STUDY.md#what-survives-occlusion)

<a name="time-alignment-and-replay"></a>
[Time alignment and replay](docs/STUDY.md#time-alignment-and-replay)

<a name="reading-the-published-evidence"></a>
[Reading the published evidence](docs/STUDY.md#reading-the-published-evidence)

<a name="reproducible-failure-study"></a>
[Reproducible failure study](docs/STUDY.md#reproducible-failure-study)

<a name="the-first-point-after-a-gap"></a>
[The first point after a gap](docs/STUDY.md#the-first-point-after-a-gap)

<a name="rendering-and-validation"></a>
[Rendering and validation](docs/STUDY.md#rendering-and-validation)

</details>
