# Report pages, experiments and data

[[Start Here]] · [[Sources]]

[Interactive study](https://romantrnt.github.io/object-tracking/?lang=en#study)   ·   [Report](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)   ·   [Русский](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf)   ·   [中文](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)   ·   [Data and methods](https://github.com/romantrnt/object-tracking/blob/41bc5e1be083bea48205acc8b1382b198aefabbe/docs/bounds.md)

The first [92-page edition](https://github.com/romantrnt/object-tracking/tree/55d8948f153398591bfaacbcddb11201b8139419) connects a single trajectory to two instruments on the same wall. [[Source record]] identifies the 56-page baseline. The intermediate 76-page edition remains pinned for older comparisons. Each experiment defines its own motion, units and denominator.

[Step through the return at 3.99 s](https://romantrnt.github.io/object-tracking/lab.html?lang=en&trial=visits-first&k=399)    ·    [Choose four points](https://romantrnt.github.io/object-tracking/lab.html?lang=en#fixture)    ·    [[102 The release check|Match the files to the measurements]]

At 3.99 s the receiver must leave a gap for OT-42 while OT-17 draws. Advance 10 ms. A new stroke starts for OT-42 only. The error shown below the packet uses simulation truth and cannot be sent to the application as confidence.

| Report | Change a condition in your browser | Return to the evidence |
|---|---|---|
| [57–58](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=57) | [Make two motions indistinguishable](https://romantrnt.github.io/object-tracking/?lang=en#twins) or [tilt the beam](https://romantrnt.github.io/object-tracking/?lang=en#incidence) | [[Two motions]] · [[Axial roll]] |
| 59–60 | [Spend eight points](https://romantrnt.github.io/object-tracking/?lang=en#centroids), then [inspect the ten returns](https://romantrnt.github.io/object-tracking/?lang=en#returns) | [[Eight image points]] · [[Stationary returns]] |
| 61–62 | [Query a runtime pose](https://romantrnt.github.io/object-tracking/?lang=en#runtime) and [change shared error](https://romantrnt.github.io/object-tracking/?lang=en#dependence) | [[Runtime pose]] · [[Dependent estimates]] |
| 63–64 | [Move the prior](https://romantrnt.github.io/object-tracking/?lang=en#masking) or [inject a closed-loop bias](https://romantrnt.github.io/object-tracking/?lang=en#closure) | [[Correlated faults]] · [[Closure test]] |
| 65–66 | [Match pose count](https://romantrnt.github.io/object-tracking/?lang=en#budgets), then [include withheld time](https://romantrnt.github.io/object-tracking/?lang=en#availability) | [[Sensor diversity]] · [[When to publish a pose]] |
| 67–69 | [Move the local frame](https://romantrnt.github.io/object-tracking/?lang=en#relative), [keep one reference](https://romantrnt.github.io/object-tracking/?lang=en#bridge) or [lose both](https://romantrnt.github.io/object-tracking/?lang=en#coast) | [[Moving reference]] · [[One extra block]] · [[Two gyroscopes]] |
| 70–71 | [Reverse time](https://romantrnt.github.io/object-tracking/?lang=en#order) or [drop radio phases](https://romantrnt.github.io/object-tracking/?lang=en#winding) | [[Path order]] · [[Phase continuity]] |
| 72 | [Watch the interval after the view clears](https://romantrnt.github.io/object-tracking/?lang=en#reentry) | [[Blackout indicator]] · [[Five consecutive outputs]] |
| 73–74 | [Use an empty-room baseline](https://romantrnt.github.io/object-tracking/?lang=en#channel) or [remove the radio signal](https://romantrnt.github.io/object-tracking/?lang=en#schedule) | [[Local radio calibration]] · [[Presence by the clock]] |
| 75–76 | [Change the scoring time](https://romantrnt.github.io/object-tracking/?lang=en#prism), then [remove the target](https://romantrnt.github.io/object-tracking/?lang=en#quiet) | [[Passive position]] · [[An empty room]] |
| [77–79](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf#page=77) | [Hold the slots fixed](https://romantrnt.github.io/object-tracking/?lang=en#capacity), then [swap the codes](https://romantrnt.github.io/object-tracking/?lang=en#assignment) | [[Device identity]] · [[Shared radio]] · [[Two independent outputs]] |
| 80–81 | [Change the deadline](https://romantrnt.github.io/object-tracking/?lang=en#deadline) or [wait after return](https://romantrnt.github.io/object-tracking/?lang=en#veto) | [[Presentation time]] · [[Blackout indicator]] · [[Joint score]] |
| 82–84 | [Move the controls](https://romantrnt.github.io/object-tracking/?lang=en#registration) and [allow for clearance](https://romantrnt.github.io/object-tracking/?lang=en#clearance) | [[Check points]] · [[Three touches]] · [[Shaft clearance]] |
| 85–88 | [Change the code](https://romantrnt.github.io/object-tracking/?lang=en#symbols), [exposure](https://romantrnt.github.io/object-tracking/?lang=en#exposure) and [focus](https://romantrnt.github.io/object-tracking/?lang=en#defocus). [Measure a side](https://romantrnt.github.io/object-tracking/?lang=en#square) | [[Optical code budget]] · [[Open shutter]] · [[Blur at the wall]] · [[Square size]] |
| 89–90 | [Age the calibration](https://romantrnt.github.io/object-tracking/?lang=en#stationary-noise) or [turn a bearing](https://romantrnt.github.io/object-tracking/?lang=en#bearings) | [[Stationary drift]] · [[Two directions]] |
| 91–92 | [Exchange the names](https://romantrnt.github.io/object-tracking/?lang=en#echoes) and [withhold a new room and person](https://romantrnt.github.io/object-tracking/?lang=en#actions) | [[Anonymous motion]] · [[Room transfer]] · [[Radio images]] |

### Offline replay and report files

[Open the local player](../lab/replay/index.html) or download the [complete 92-page edition](https://github.com/romantrnt/object-tracking/tree/41bc5e1be083bea48205acc8b1382b198aefabbe/dist). Use the [release procedure](https://github.com/romantrnt/object-tracking/blob/41bc5e1be083bea48205acc8b1382b198aefabbe/docs/bounds.md#visits) to regenerate the tables. A result in this series belongs to a single experiment, schedule and scoring method.

### The 76-page comparison

For the earlier comparison, open the self-contained [HTML](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/dist/index.html) or [report](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/dist/Object-Tracking-EN.pdf). For the original teaching simulator use [[WASM bench]]. [Source files](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs) and the [original checkout](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) are separate. The earlier [source commit](https://github.com/romantrnt/object-tracking/commit/a1b4f0b02a072add1b7d21f3f60de26fedce2664) and [Pages commit](https://github.com/romantrnt/object-tracking/commit/9e1bed160d3531ee0dc829e8a3d7aefe21d76568) identify the edition checked in [[67 The public edition]].
