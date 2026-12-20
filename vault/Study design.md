*Object Tracking  /  Experimental contract*    ·    [[Start Here]]   ·   [[Lab Notebook]]

# When would the design fail?

Each of two equivalent instruments must work alone or together in the same room. Joining, leaving, losing sight or returning in any order must preserve the other instrument’s identity, state and stroke. [[Device identity]] defines the outputs. Score each device against its own solo run and score the time when both can operate. Earlier single-device trials establish the baseline.

Fix a reference point on the positive body Y axis, 180 mm from the IMU in the navigation studies. Let $P$ and $\hat P$ be its true and estimated positions. For a sampled interval $I$, measure

$$E_I=1000 \max_{k\in I}\|\hat P_k-P_k\|_2\quad\mathrm{mm}.$$

A single value above 20 mm fails the sampled test. An invalid slot fails continuous tracking. Keep suppressed estimates in diagnostic plots. Score the wall in its own coordinates and the display against truth at the time of light.

| Evidence | Controlled change | Question |
|---|---|---|
| [Timing engine](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/lib.rs) | Channel loss and arrival time | Does an age gate protect the first point back? |
| [Local geometry](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/survey.md) | Sensor placement and cover | Is the target observable? |
| [Triangulation](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/rays.py) | Choice of four views | Does geometry help with a fixed observation count? |
| [Inertial study](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.md) | Range quality | When does a correction make drift worse? |
| [Four streams](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/chain.md) | Capture time or delivery time | What can the filter know by a deadline? |

**Plan.** Reconstruct each experiment on its own clock and motion. Pair samples by draw. Check exact counterexamples and failed trials before interpreting medians. Compare new routes only within a stated model. Reserve physical conclusions for [external reference trials](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/fieldwork.md).

The project begins with [[Source record]] and [[01 Rebuild]].

Read the first derivation in [[Room and rays]].

## Measurement routes

Start with [[Frames and units]]. Follow the body with [[IMU]], then follow light from [[IR cameras|emitting LEDs]] to the camera or from a [[Lighthouse]] station to the moving receiver. The [[UWB]] tag constrains a different point. Use [[Packet clocks]] to decide which observations could affect a given sample.

## Controlled comparisons

Begin with the teaching model in [[Fixed gain replay]]. The [[Release rule]] experiment changes the failure window. Rebuild uncertainty in [[Square root ESKF]], then compare measurements in [[Synchronous gap]], [[Delayed fusion]] and [[Weak bias]].

Use [[Field protocol]] to plan the independent hardware check and [[Cold start]] to choose the correct scoring window.

![[mark.svg|60]]

[[Sensor diversity]] compares equal pose counts, correlated errors, staggered loss and equal nominal scalar budgets.

The [[When to publish a pose|coverage comparison]] retains separate 20 mm absolute centre and tip scores, a 50 mm wall diagnostic and an explicit withheld-time denominator. [[Eight image points]] and [[Two motions]] give independent failures of different outputs.

## An optional reference

Room-to-object tracking is the principal design. A [[Moving reference]] provides a short-range comparison. [[One extra block]] tests the value of independent optical availability, including a direct room view. [[Two gyroscopes]] isolates what remains when neither object nor block is visible.

## Two equivalent instruments

Either instrument can operate alone. When both are present the room is shared. Evaluate each against its own solo trajectory, then check both together. The output must identify the physical instrument on every request, including a predicted or unavailable answer. A visit, sequence or stream index cannot replace that identity. [[72 Which instrument came back]] specifies independent entry, loss, departure and return. All original single-body statistics retain their original scope.
