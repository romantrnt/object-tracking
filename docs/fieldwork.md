# Measurement protocol

### Define the envelope before testing

Calibrate two equivalent units separately. Keep each unit’s mounting and lever arm fixed between its solo and paired runs. Record the dimensions of the room, working heights, supported speed and angular rate, illumination, simultaneous users and total permitted outage. State how far the working point may be from the wall. Label the 20 mm criterion as a maximum Euclidean tip error. Specify an independent tolerance for the surface hit.

### Reference system

* Use surveyed fiducials for the room frame. Reserve a disjoint set of check points.
* For opaque occluders, use a fixture with encoders and an independently measured transform from its endpoint to the tip. Estimate backlash and timestamp uncertainty first.
* Record reference and device data on a common time axis. Keep raw device times, sequence numbers, clock fits and packet arrival times. Reject measurements from a previous session.
* Measure both the computed hit and the visible spot. A synchronized camera observing the fixture and display can quantify motion-to-light lag. Verify its own exposure timing.

### Trial matrix

| Variable | Example conditions |
|---|---|
| Position | Centre, each wall, each corner and the vertical limits |
| Grip | Normal, reversed, markers partly covered |
| Motion | Static dwell, straight sweep, figure eight, abrupt reversal, roll |
| Occluder | Fabric, moving screen, hand, person, complete wrap |
| Occlusion duration | 20, 50, 100, 250, 500, 1000 and 2000 ms |
| Optical sources | Each group alone, each pair, all on with the projector |
| Radio | Clear path, antenna next to hand, body shadowing, metal nearby |
| Recovery | Reacquire at the original position and after concealed movement |
| Identity | Two identical units crossing paths under partial occlusion |

Repeat each relevant cell at the declared speed limits. Randomize the route order, retain a held-out route and log the calibration revision. Test the camera geometry near the floor where overhead coverage may be weakest.

### Two instruments on one clock

1. Give each physical unit an independent reference label outside the tracking system. Record the binding before the first capture. Compare the label at acquisition, association and display. A correctly formatted packet sent to the wrong device counts as a failure.
2. Run A alone, B alone, both orders of entry, simultaneous entry and simultaneous return. Let each leave and re-enter while the other keeps drawing. Cross the image projections, cover one or both codes, delay a packet from a closed visit and repeat after swapping symbols between bodies.
3. First leave the absent unit’s slots unused. Then let one unit use every slot to measure the cost of sharing. Log exposure indices, failed decodes, sweep timestamps, distinct radio exchanges, retries, queue depth and the time both outputs become visible. Count a transaction reported at two endpoints only once.
4. Compare each device with its matched solo reference. Report track swaps, foreign inputs, gaps, restart delay, time until the first valid hit, changes to the uninterrupted stroke and requests where both were correct together. Preserve censored returns and use the full time each unit was present as the denominator. A device absent from the room still needs an explicit end to its last stroke.

Use the [replay](https://romantrnt.github.io/object-tracking/lab.html?lang=en&trial=visits-first&k=399) to test the receiver before connecting hardware. Its records are simulated. Score the real data independently, including errors made by the device identification hardware.

### Log format

Copy [observations.csv](observations.csv) and supply one row per expected sample time. Use 1 for a valid estimate and 0 for loss. For invalid rows preserve time and identity even when pose fields are empty. Fill missing expected rows explicitly before scoring. Use SI units, nanosecond timestamps on the same monotonic clock and xyzw quaternions. Leave wall fields blank when no wall observation exists.

```sh
python3 docs/analysis.py measurements.csv
```

The helper groups by run, object, scenario and calibration. It reports nearest-rank P50, P95, P99 and maximum on matched values, geodesic orientation error (both signs of a unit quaternion are equivalent), count of tip violations and errors on first valid wall samples after gaps. The first valid sample may have no corresponding hit. A closed gap runs from the first invalid timestamp until the next valid one. A trailing gap has a lower bound only. Missing timestamps cannot be recovered from a sparse log. Compare with the independent reference cadence before interpreting availability.

**Timing.** Use acquisition time for sample_time_ns. Record the arrival time separately. Leave light_time_ns empty unless an independent optical sensor can associate the actual displayed change with the sample. A TouchDesigner submission timestamp omits display buffering and scanout. To measure motion to light, establish the physical motion event on a common timebase and include the interval from that event to acquisition. Report clock fit residuals, offset, drift, frame rate and trigger uncertainty for each session. Repeat with fast turns and with motion reversals.

**Calibration.** Estimate intrinsics first. Solve camera extrinsics on shared targets, refine reprojections jointly and reserve separate check points. Align Lighthouse through rigid poses, survey UWB antenna centres and test individual range offsets. Fit the body-to-tip vector with a fixed pivot over diverse rotations. Keep the residuals by device and position. A displaced node should be isolated and re-surveyed if its check residuals persist while others stay small. A common shift requires a fixed external reference. The simulator does not perform automatic recalibration.

**Paired comparison.** Follow the [comparison design](comparison.md). Repeat static holds and dynamic paths after remounting. For each static check point record the mean signed XYZ error and spread about that mean separately. Stratify dynamic errors by translation speed, angular rate and acceleration using the independent reference. Repeat with each active infrared source alone and then together, with unchanged exposure and motion. Report dropout and false detection rates. Keep marker identity errors and new stroke IDs for direct inspection.

### Decision rule

For the full tested envelope, compare peak tip error plus reference uncertainty and timing allowance with 20 mm. For continuous tracking, any invalid or missing time slot fails the run independently of positional accuracy. Report worst-case hit error and roll separately. Publish unsuccessful trials alongside successful ones. A finite validation run cannot establish coverage for arbitrary occlusion duration or untested materials.
