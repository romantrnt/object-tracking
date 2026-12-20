*Instrument   /   Compiled simulator*   ·   [[02 WASM export]]

# Two ways to interrogate one model

Use `bash open.sh simulator` from the lab folder to play the original engine in a browser. Two photographs are linked at source in this copy. [Offline file](../lab/reference/simulator.html?lang=en&moment=radio#fusion). It starts paused on a radio correction. At 4.098 s download the CSV, step once to 4.118 s, then increase radio lag by 2 ms at the original bookmark. A change in capture time and a change in delivery time produce different answers. See [[Fixed gain replay]] for the reconstructed state trajectory.

## Beyond the controls

The [bridge](../lab/tools/abi.cjs) instantiates [engine.wasm](../lab/results/reference/engine.wasm) directly from the offline rebuild. It calls [pose and smoothing](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/lib.rs), [strapdown and rotation](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/studies.rs), [visibility](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/room.rs) and the original [layout module](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/layout.mjs). The [independent check](../lab/src/wasm_audit.py) supplies inputs without calling the Rust formulas.

| Entry | Check | Cases | Largest absolute difference |
|---|---|---:|---:|
| `pose` | Intrinsic ZXY, finite target | 2,084 | $4.45·10^{-15}$ |
| `rotation_error` | Rotation composition | 1,024 | $1.50·10^{-13}$ deg |
| `strapdown` | 2D specific force, three time intervals | 1,024 | $6.67·10^{-15}$ |
| `alpha` | Time constant form | 1,024 | $2.23·10^{-16}$ |
| `visible` | Segment and box separating axes | 4,096 | 0 differing bitmasks |

Pose and inertial columns have different native units. Their last column is a numerical audit. It is not a sensor specification. For `pose`, angles enter in degrees. For `rotation_error` the two sets enter in radians. Both use the sign convention in [[Frames and units]]. Invalid surface slots are compared separately from finite values.

For [[IMU]] the control rotates specific force into the world before subtracting gravity. It splits acceleration at 0.5 and 1.5 s, integrates each completed interval exactly and tests the instantaneous channel separately at the endpoints. The elementary model is independent of the sample clocks in [[Delayed fusion]].

[[25 Grip sweep]] bridges the website’s 36% band to individual rays. [Run diagnostics](../lab/results/abi/summary.json) · [Inputs and outputs](../lab/results/abi/cases.npz) · [Layout masks](../lab/results/abi/grips.csv) · [Notebook 13](../lab/notebooks/13-Grip.ipynb) · [Browser session](../lab/results/browser/session.json)
