*Method    /    Output contract v2*    ·    [[Study design]]    ·    [[75 A stroke belongs to one instrument]]

# Two devices, one room

Both instruments are equivalent. Either can be the only one present. A drawing application needs a durable answer to **which physical instrument owns this sample**, including when no pose can be issued. In this reference implementation every 10 ms request returns a record for each configured ID. OT-17 and OT-42 are synthetic examples.

| Field | Meaning |
|---|---|
| `device_id` | Stable registered physical identity. Keep through loss and re-entry. Array position and left/right order have no meaning. |
| `visit`, `seq` | A control event opens a new generation for that device only. Number samples within the visit. Retire old generations even if they arrive after a restart. |
| `pose_us`, `optical_us` | Requested estimate epoch and latest accepted optical capture in a common clock. Receipt, processing and time of light remain separate. |
| `valid` | Centre, attitude, tip, axis and wall are explicit. A valid pose can point outside the wall. |
| `centre_m`, `xyzw` | Room coordinates in metres, body-to-room quaternion in vector-first order. |
| `tip_m`, `axis`, `wall_xz_m` | Centre plus 180 mm along body +Y, its rotated unit direction and the forward intersection with the finite wall at room Y = 10 m. |
| `trigger`, `stroke` | Button and stroke state local to the instrument. Never connect two visits or fill in an unavailable stroke. |

## What can the application use?

- **current** — an estimate with accepted optical evidence at most 30 ms old. Draw only with a valid wall point, an active trigger and an unbroken stream.
- **predicted** — evidence older than 30 ms through 80 ms. Permit a labelled preview only. End the current stroke.
- **unavailable** — emit the ID, generation, time and reason. Return null for all geometry. Never leave an old point on screen as a new answer.

For this test, first acquire at least 80 ms between the first and latest optical capture. Require $\sqrt{\mathrm{tr}(P_{tip})}\leq20$ mm. This internal uncertainty proxy and the freshness windows are design choices. They cannot certify a maximum error. The receiver separately checks age on **use** and expires delivery after 30 ms. Clock synchronization, control events, trigger input and source identity binding require physical verification. [[Runtime pose]] explains why a predicted pose timestamp cannot substitute for optical recency.

## Where identity is protected

1. The controller binds each radio, inertial stream and optical code to one device and one visit. Unknown or duplicated symbols yield no camera update. Never initialize from which observation arrived first.
2. One dispatcher schedules both devices. [Routes and fixed-lag state](../lab/experiments/paired/tracker.py) keep each 120 ms history separate. A late packet retains its original visit. Shared sensor limits precede the two estimators.
3. A [strict JSON Lines receiver](../lab/experiments/paired/wire.py) compares transport binding and payload, validates shape, timing and ray geometry and maintains two independent stroke histories. [Receiver tests](../lab/experiments/paired/test_wire.py) inject malformed and delayed messages. [Read a real simulation stream](../lab/results/DP-001/visits-first/poses.jsonl.gz) against [stroke events](../lab/results/DP-001/visits-first/actions.csv).

A valid but transposed physical code can pass every syntactic check. This is an experimentally tested failure in the coded camera control. Reject ambiguous associations and cross-check with separately bound observations before changing a physical assignment. [[Identity loss]] concerns markers on one instrument. [[Shared radio]] tests how many absolute observations two histories can expect. [[Release rule]] separates apparent freshness from measured error.

See [[Two independent outputs]] for solo parity, shared capacity, withheld time and the swap controls.

[[Optical code budget]] tests what happens when the registered symbols have different decoding coverage even with only one device present.

**Consumer check.** [[86 Read the wire]] follows the original device packets through a browser, including a missing device, a new visit and an intentionally wrong assignment.

[[Concurrent cameras]] puts the same visit rules behind a shared, timed stereo job.

[[Anonymous motion]] constructs two possible device assignments with the same perfect inertial records and an identical multiset of reflected-path observations.
