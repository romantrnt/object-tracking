*Field work   /   Proposed, unmeasured*

# How to run the physical trial

No hardware trial has been recorded. The files here are a rehearsal for a measurement campaign using the [original field procedure](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/fieldwork.md). The [filled example](../lab/results/field/observations-SYNTHETIC.csv) contains simulated estimates and reference values only.

## 1   Declare the envelope

Freeze the object, tip side, firmware, marker map, calibration, room, working heights, range of speeds and angular rates, grip, lighting, simultaneous wands, occluder materials and requested start time. State separate tip, wall, latency and interruption requirements. Keep the 20 mm tip maximum in [[Study design]]. Choose the wall tolerance before seeing data.

Use the [planned matrix](../lab/results/field/planned-matrix.csv) as a starting design. It has 2,268 **unperformed** assignments with three repeats, three zones, seven outage durations from 20 to 2,000 ms, three covers, three radio conditions and four motions. The order is randomized within repeat and partition using seed 33082. Keep the crossing figure eight sealed until all tuning is frozen. Add no-occluder baselines, projector on/off, per-source tests, static dwell, reversed grip, vertical limits and two identified wands crossing. A planned row carries no measurement.

## 2   Establish an independent reference

Survey fiducials and reserve a disjoint check set. Use an encoder fixture or a reference that remains observable through the tested obstruction. Record backlash, repeatability, tip alignment, reference dynamic error and reference clock error separately. Validate the endpoint with the [[Pivot fit]] and two-depth sighting. Use [[Sensor calibration]] for the inertial axes, camera and anchor surveys with independent controls, and [[Clock alignment]] for a common monotonic time base.

A synchronized reference camera or instrumented screen measures the **visible** spot. Record exposure midpoint, scanout assumptions and the latency of that reference. Computed intersections do not measure photons. Preserve both whenever possible. Use device logs with session, sequence, firmware, serial-to-object mapping and synchronization events. Keep raw captures separate from fitted parameters.

## 3   Materialize every slot

Copy [observations.csv](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/observations.csv) for a new trial. Per run, object, scenario and calibration use a predeclared start, period and count. Times are integer ns on one monotonic axis, positions metres, quaternions xyzw. An invalid row keeps identity and time. Missing rows are counted by the strict validator as unavailable. Missing reference support must be reported explicitly and reacquired before any deployment decision.

The position comparison uses reference at the pose timestamp. Compare the displayed point with reference at the actual exposure time. A fresh stroke ID after every interruption prevents drawing through a gap. [[Identity loss]] and [[Cold start]] supply separate tests of association and readiness.

## 4   Score before interpreting

For a conservative allowance in mm, one possible bounded-error budget is

$$
B=B_{\rm reference}+B_{\rm alignment}+1000\,v_{\max}\Delta t+D_{\rm sampling}.
$$

Here $\Delta t$ is the worst verified clock uncertainty in seconds, $v_{\max}$ is a bound on tip speed in m/s, and $D_{\rm sampling}$ covers any claim about the interval between samples. Use a relative speed bound appropriate to both traces for intersample interpolation. Document how each term was obtained and avoid double counting. With only sampled claims, make that limitation explicit. Do not insert an RMS as a worst-case bound.

Require every expected slot valid and $\max e_P+B\le20$ mm. Missing allowance prevents a positive decision. Wall matches, rotation, roll, false identities, reconnects and motion-to-light delay remain independent checks. The code labels the **continuous tip** decision alone.

```sh
cd vault/lab
export OT_RUN=results
. tools/env.sh
input="results/field/observations-SYNTHETIC.csv"
python "reference/docs/analysis.py" "$input"
python src/evaluate.py "$input" --start-ns 10000000 --step-ns 10000000 --count 420 --allowance-mm 2
```

The 2 mm allowance above only exercises the decision code. Omitting it changes an otherwise passing label to **unassessed**. A real trial needs its own grid, calibration and justified allowance. This reader expects rectangular wall coordinates in the specified 10 × 3 m convention.

[Example design](../lab/results/field/design.json) · [Scoring code](../lab/src/evaluate.py) · [Full results](../lab/results/field/scores.json) · [Dry run](../lab/notebooks/11-Field-check.ipynb) · [[23 Whole session]]

Record a before-cover fiducial and uninterrupted independent truth through release. [[Stationary returns]] shows how much information is lost when only recovered positions are logged.

## Optional moving block

Measure the same movements with and without a single [[Moving reference]]. Register the block and object independently to the external reference. Record raw block-to-object measurements, local quality, block gyro, absolute block pose and both exposure clocks. Cover the object alone, then both. Repeat after remounting, moving nearby electronics and deliberately varying relative motion. Include a separate direct room view at 25 Hz as a control if it can see the object. Compare the 0.5° mounting and 10 ms timing interventions in [[One extra block]]. Repeat on held-out operators and placements before selecting a block.

## Independent calibration and two tools

Qualify the as-built controls and probe seats. [[Three touches]] shows why the control residual alone cannot qualify a reference. Hold out physically distinct check locations at the centre, edges and corners. Fit only to the designated controls. Report the checks in the surveyed room frame, with no trajectory alignment. Separately measure the body-to-tip transform of each serialised tool after remount. Use [[Shaft clearance]] to check whether the fixture can support independent tilt and roll samples. Record the physical clearance and observed directions.

Run OT-17 alone, OT-42 alone, both together, then swap which one stays in the room. Repeat crossings and a shared screen pass under matched optical and radio schedules. Record the actual hardware identifiers, frame clocks and visit numbers in a protected run manifest. Use anonymous test IDs in shared records. A reference failure is its own flag. Score availability, wrong identity and strokes across gaps before conditional pose accuracy. [[Device identity]] · [[Two independent outputs]] · [[Presentation time]].
