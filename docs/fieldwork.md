# Measurement protocol

### Define the envelope before testing

Use the same calibrated object in each run. Record the dimensions of the room, working heights, supported speed and angular rate, illumination, simultaneous users and total permitted outage. State how far the working point may be from the wall. Label the 20 mm criterion as a maximum Euclidean tip error. Specify an independent tolerance for the surface hit.

### Reference system

* Use surveyed fiducials for the room frame. Reserve a disjoint set of check points.
* For opaque occluders, use a fixture with encoders and an independently measured transform from its endpoint to the tip. Estimate backlash and timestamp uncertainty first.
* Record reference and device data on a common time axis. Keep raw device times, sequence numbers, clock fits and packet arrival times. Reject measurements from a previous session.
* Measure both the computed hit and the visible spot. A synchronized camera observing the fixture and display can quantify motion-to-light lag. Verify its own exposure timing.

### Trial matrix

| Variable | Example levels for a pilot |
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

### Log format

Copy [observations.csv](observations.csv) and supply one row per expected sample time. Use 1 for a valid estimate and 0 for loss. For invalid rows preserve time and identity even when pose fields are empty. Fill missing expected rows explicitly before scoring. Use SI units, nanosecond timestamps on the same monotonic clock and xyzw quaternions. Leave wall fields blank when no wall observation exists.

```sh
python3 docs/analysis.py measurements.csv
```

The helper reports the count of valid samples, the number of matched wall hits, nearest-rank P95 and maxima for matched errors, sample intervals and arrival delays. It does not automatically certify a system. Calculate orientation, longest outage, time to recovery, identity swaps and first-frame jumps separately. Check the number of expected rows against the reference clock. An absent row must never count as a successful measurement.

### Decision rule

For the full tested envelope, compare peak tip error plus reference uncertainty and timing allowance with 20 mm. In a continuous-tracking contract, any invalid or missing time slot fails the run independently of positional accuracy. Report worst-case hit error and roll separately. Publish unsuccessful trials alongside successful ones. A finite validation run cannot establish coverage for arbitrary occlusion duration or untested materials.
