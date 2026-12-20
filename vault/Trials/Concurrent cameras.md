*Two instruments    /    XR-001, XS-003 → XB-001 → XE-002*    ·    [[96 Two workers]]    ·    [[Device identity]]

# Concurrent cameras

**Question.** When a second instrument enters, can the first still use fresh optical evidence? The two cameras now read in parallel on the test host. Each has its own decoder. Within one pair all accepted corners still feed the original stereo pose solver. Camera inputs are synthetic. The compute times are measured. The transport, filtering deadline, display and other sensor paths are simulated.

## A tail on a quiet background

|Setting|Median, ms|P95|P99|Max|By 8 ms|
|---|---:|---:|---:|---:|---:|
|OT-17 alone · two workers|3.65|4.29|4.75|4.94|200|
|OT-42 alone · two workers|3.56|4.49|4.78|4.90|200|
|Both · serial|8.35|9.49|10.12|11.44|47|
|Both · two workers|5.48|6.19|7.55|20.47|199|

*200 pairs per row, alternating which implementation runs first. One software thread per lens, followed by both pose solves on the caller. Host has four physical cores and eight logical processors. [Timings](../lab/results/XB-001/cost.csv) · [Every exposure](../lab/results/XB-001/latency.csv) · [Machine and input metadata](../lab/results/XB-001/setup.json). This is one time series per setting. Repeated filter draws reuse it.*

At 3.98 s the service took 20.47 ms. After 2 ms assumed delivery, the receiving tick was 4.01 s. It could first influence the screen at 4.02 s. An optical reading 40 ms old can help the estimate but fails the 30 ms freshness test on its own. [[Camera service]] explains why the background can break this throughput.

## Evaluate each hand and both together

Continuous clear visits give 25,568 eligible display instants for each ID over 32 draws. Each hand alone under parallel service had 25,280 correct current outputs. Every row below uses both hands in the room. A joint success requires both current outputs to meet all three distance budgets at the same instant.

|Stereo jobs + sweep|OT-17 correct|OT-42 correct|Both correct|
|---|---:|---:|---:|
|Prior serial solver|12,960|12,704|12,704|
|Fast serial|20,480|19,712|19,712|
|Two workers|25,216|24,448|24,448|
|Release at 10 ms or discard|25,216|24,448|24,448|
|Release at 20 ms or discard|18,944|18,560|18,560|

[Prior service](../lab/results/XE-001/counts.csv) · [Current, predicted and gated](../lab/results/XE-002/counts.csv) · [Simultaneous score](../lab/results/XE-002/joint.csv) · [Per-job delays](../lab/results/XE-002/jobs.csv). The first hand lost two current instants per draw. The other lost another 24, matching twelve missing two-view exposures and two fresh instants each. A fixed later slot can even out delays at the expense of availability. The original 80 ms preview and current designations remain distinct.

## The other hand returns

In the clear schedule in which OT-17 stays, it retained 25,216 current successes. OT-42 stayed in the other ordering and retained 24,640. No observation reached the wrong registered ID under the assumed bindings, and reversing dispatch reproduced state digests. The comparison includes 186 stale or absent-visit rejections across schedules and their controls. [Routes](../lab/results/XE-002/route.csv) · [One serialized visit stream](../lab/results/XE-002/room-photo-parallel-dual-clear-first/poses.jsonl.gz) · [Recovery](../lab/results/XE-002/recovery.csv).

With mixed loss and uninterrupted visits the two workers produced 29,824 current samples with 13 wrong. [[Release rule]] retained 28,544 with zero wrong. With OT-17 leaving and returning it still let 13 wrong samples through. With both continuously present, clear optics but 1.10 px blur, **14,644 of 48,256 current outputs** were wrong. Even the stricter guard admitted 13,641 wrong. Timing and identity checks cannot repair a biased angle. [Draws](../lab/results/XE-002/draws.csv.gz) · [Time trace](../lab/results/XE-002/presentation.csv.gz).

The next requirement for a prototype is a simultaneous, textured, illuminated two-device test with coded bindings, measured exposure midpoint, a shared load trace and an external reference for the tip and wall. No hardware capacity or maximum-error guarantee follows from this bench.

[[98 A width the camera can see]] tests whether a broader fitted kernel protects the angle.

[[Blur at the wall]] compares the measured deadline and an equal service allowance after fitting blur. The recovery and long-exposure results differ.
