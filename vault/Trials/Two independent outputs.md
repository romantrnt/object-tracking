*Synthetic experiments    /    DP-001 · DC-002 · DS-001*    ·    [[Device identity]]    ·    [[77 The crossing between exposures]]

# Two independent outputs

**One room, two histories.** The application receives a device ID on every response. An optical swap can leave that ID perfectly intact while moving the wrong body. Check the physical binding, the estimated geometry and the time of use separately.

![[two-visits.svg]]

*The first of four arrival patterns. [[84 A break in the trace|See the tip and wall at 4.27 s]]. Follow both histories in [[Instrument gallery|the native viewer]]. [[Presentation time]] measures how much is still current on use.*

## A visit belongs to one device

Each trial requests 800 updates at 100 Hz per registered device. OT-17 can stay while OT-42 leaves twice, or the roles can reverse. One absence lasts just **20 ms**, shorter than a delayed range packet's transit. Two further traces include overlapping visits, simultaneous returns and joint absence. See [the four visit schedules](../lab/results/DP-001/assumptions.json), [raw captures](../lab/results/DP-001/visits-first/channels.csv), [decisions](../lab/results/DP-001/visits-first/decisions.csv) and [consumer actions](../lab/results/DP-001/visits-first/actions.csv).

All 16 comparisons with the corresponding solo device and both reversed-order checks matched exactly on hashed histories, estimates and errors. Packet accounting is separate. Each solo experiment retained its original slots, including the gaps. [Comparison keys](../lab/results/DP-001/parity.csv) · [hash definition](../lab/experiments/paired/evaluate_pair.py). This isolates lifecycle effects. A solo device using all capacity gets a different input.

| Room schedule | OT-17 current / preview | OT-42 current / preview | Largest issued tip errors, mm |
|---|---:|---:|---:|
| Double camera and radio budget | 791 / 0 | 791 / 0 | 12.02 · 13.17 |
| First device takes all contested slots | 791 / 0 | 396 / 393 | 12.02 · 33.56 |
| Equal counts, alternating camera | 594 / 197 | 790 / 0 | 18.27 · 21.38 |
| Equal counts, shared exposure | 790 / 0 | 790 / 0 | 20.85 · 24.49 |
| Shared exposure, mixed loss | 423 / 15 | 532 / 10 | 20.85 · 24.49 |

*Counts per 800 ticks at the producer. All remaining ticks were unavailable. Maxima span 32 draws and include previews. The first four conditions have clear sight. The shared budget allows 25 camera results and 50 scalar ranges per second per device, plus a 25 Hz receiver-side sweep service. The doubled case doubles only camera and range quotas.* [Full limits](../lab/results/DS-001/limits.csv) · [cost by source](../lab/results/DP-001/streams.csv) · [phase scan](../lab/results/DP-001/phase-scan.csv)

Two optical proxies supply full poses with per-axis noise of 4 mm / 0.18° and 7 mm / 0.30°. The camera and sweep differ in direction, scheduling and identity. Raw pixel and timing reconstruction are separate tests in [[Pixel reconstruction]] and [[Sweep observability]]. The room filter uses 120 ms of IMU history. It consumes individual ranges to an offset antenna, 60 mm standard deviation, delayed 30–90 ms. A range by itself cannot bind a camera detection.

## What is withheld?

Both optical paths fail together from 1.68 to 3.68 s and 6.96 to 7.53 s. OT-17 also loses them alone from 4.50 to 5.60 s. Over 25,600 paired requests, **13,504** had two current answers and **13,498** also met all three error checks. Both were available including previews on 13,984 requests. [Joint denominators](../lab/results/DP-001/joint.csv). OT-17 and OT-42 had respectively 3.62 and 2.58 s without an output per 8 s. After the first gap each resumed current reporting in 20 ms. Five consecutive good samples were confirmed in 60 ms. The latter is a retrospective score using truth. [Return times](../lab/results/DS-001/return-time.csv)

The hidden estimate still runs. Median peak tip error during the 2 s gap fell from **54.88 to 39.24 mm** and **67.94 to 47.16 mm** when clean radio was added. Within-draw median differences were −21.24 mm [−28.34, −5.98] and −14.27 mm [−30.80, −9.45] with paired percentile 95% intervals. Only 2 and 0 of 32 peak errors met 20 mm. Removing the gate with +450 mm error on two anchors for OT-17 pushed its median peak to 319.03 mm. The open gate changes both estimators. [All comparisons](../lab/results/DS-001/ablation.csv)

Replaying only the one-initiator schedule from [[Shared radio]] yielded 47.55 and 53.18 mm. Each noise draw first takes the median over eight nonoverlapping windows. These are simulated values at recorded opportunities. The vehicle ranges and motion stay outside the room filter. [Schedule transfer](../lab/results/DP-001/schedule-scores.csv)

## Can the camera be trusted?

![[two-codes.svg]]

The instruments have at least 500 mm physical separation while crossing in an image. Shift the motion by 20 ms, suppress four merged exposures, then transpose two otherwise valid camera symbols from tick 208 through 340. Assignment uses only available centres and receiver history. The consistency radius is 60 mm plus 2 m/s times capture separation. Each accepted correspondence must have a unique feasible row and column.

| Fault and rule | Wrongly assigned inputs per device, one trajectory | Current ticks per device per draw | Current outputs outside limits, OT-17 · OT-42 |
|---|---:|---:|---:|
| Swapped camera, trust symbol | 32 | 782 | 13,809 · 15,602 |
| Swapped camera, require confirmation | 0 | 718 | 1 · 3 |
| Erased symbol, repair unique matches | 0 | 782 | 1 · 3 |
| Both bindings swapped, require confirmation | 66 | 780 | 16,434 · 17,682 |

*Last column totals 32 draws. A failure means centre or tip above 20 mm, or no valid wall hit within 50 mm. This last limit is exploratory. Counts include ordinary estimation errors with correct identity.* [Input routes](../lab/results/DC-002/streams.csv) · [joint results](../lab/results/DC-002/joint.csv) · [camera-only swap](../lab/results/DC-002/swap-confirm/timeline.csv) · [common failure](../lab/results/DC-002/both_swapped/timeline.csv)

If the witness disappears, requiring it also rejects real camera data. During a 1.6 s sweep gap both histories then have 161 unavailable ticks each. A 120 mm sweep offset generates convincing wrong poses even when the symbols are correct. A second channel helps only when its identity and geometry are independently calibrated. A physical trial must verify code visibility, concurrent clocks, occlusion, interference, bandwidth and re-enrolment at the receiver. [[Field protocol]] · [[Identity loss]] · [[Release rule]]

[[Optical code budget]] replaces the assumed symbols with actual decoded synthetic images in a separate front-end test.

[[Two hands on one clock]] replaces the fixed camera service with decoded, timed exposures. The original solo equivalence no longer holds.
