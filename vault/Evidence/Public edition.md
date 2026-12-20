*Object Tracking  /  Public edition*   ·   [[Start Here]]   ·   [[Sources]]

# Read the experiment and test its assumptions

[Live lab](https://romantrnt.github.io/object-tracking/?lang=en#study)   ·   [Report](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)   ·   [Русский](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf)   ·   [中文](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)   ·   [Data and methods](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bounds.md)

The reference revision in [[Source record]] has 56 pages. The edition dated 20 December adds twenty controlled questions, pages **57–76**. Underlying motion, units and denominators vary between experiments. Only compare numbers directly within an explicitly matched comparison.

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

### Keep a version on disk

Open the self-contained [HTML](https://romantrnt.github.io/object-tracking/) or [report](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/dist/Object-Tracking-EN.pdf). For the earlier teaching simulator use [[WASM bench]]. [New code](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs) and the [original checkout](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) are separate. The [source commit](https://github.com/romantrnt/object-tracking/commit/a1b4f0b02a072add1b7d21f3f60de26fedce2664) and [Pages commit](https://github.com/romantrnt/object-tracking/commit/9e1bed160d3531ee0dc829e8a3d7aefe21d76568) identify the edition checked in [[67 The public edition]].
