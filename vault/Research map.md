*Object Tracking   /   Reading routes*

# Choose a failure to investigate

Start with one of the questions below. A method explains what the experiment can tell you. A numbered entry records what happened during development. Each result links to the actual stored data.

## The screen closes

Follow the [[Fixed gain replay]] until the first 20 mm crossing. Open [[03 Replay]] to compare optically hidden states with published output. Then inspect [[04 False restart]], where a plausible release fails inside a 100 ms window. Use [[06 State test]] to isolate velocity before reading the [[Release rule|causal repair and its limit]].

## A position is right in the wrong frame

Read [[Frames and units]] before comparing [[IR cameras]] with [[Lighthouse]]. The single-tag counterexample in [[Room and rays]] shows exactly what [[UWB]] cannot recover. Follow [[05 Four rays]] into the spatial holdout and compare the common translation in [[Weak bias]].

## A packet arrives after the answer

Trace a single observation along [[Packet clocks]]. The [[IMU]] keeps the state moving until a correction arrives. [[Square root ESKF]] explains the measurement update and [[08 QR filter]] tests its derivative and covariance. Separate [[Synchronous gap]] from [[Delayed fusion]] before using [[10 Clock test]] to assign the error to a stream.

## A second reference moves

A [[Moving reference]] can locate an object within reach. [[One extra block]] measures how much a new direction or a full pose helped against 64 repeats of the same room trajectory. When both optical paths fail, [[Two gyroscopes]] asks whether a relative rotation can still reduce drift. [[Axial roll]] isolates the rotation a five-coordinate sensor can lose and tests its effect on a beam.

## Watch or reproduce

The [[Instrument gallery]] identifies actual application captures and commands. The [[Lab Notebook]] records the development sequence. [[Source record]] pins the original code and reports. [[Study design]] fixes the rule used to call a trial a failure.

## Reading the graph

Open **Graph view** with **Ctrl+G**. Zoom with **+** and **−** or the wheel. Use **Open local graph** in the command palette from a result page and set depth 2 to see its assumptions, instruments and trials. Click a node to follow it.

| Colour | What it leads to |
|---|---|
| Gold | Research questions and navigation |
| Blue, green, violet, amber | Cameras, Lighthouse, radio, inertial |
| Periwinkle | Geometry, clocks and estimation methods |
| Coral | Trials and counterexamples |
| Turquoise | Software and fixtures |
| Slate | Source and evidence |
| Sand | Dated development entries |

The numbered labels are short so the whole graph remains readable. Full titles stay in the [[Lab Notebook]]. Images are embedded in the notes and hidden as graph nodes. See [Obsidian's graph controls](https://obsidian.md/help/plugins/graph).

## The tip agrees while the wall moves

Start with [[Stationary returns]] to see why stable short-term numbers can fail. [[Runtime pose]] and [[Dependent estimates]] isolate a data-interface risk. Then switch to raw measurements in [[Two motions]]. [[Window rank]] and [[Sensor diversity]] test what a new view or independent modality would add.

## Two real instruments disagree

[[Path order]] shows the distance to a trajectory at the wrong time. Follow [[Paired returns]] to a common stand, then [[Stationary returns]] to a fixed tip. Compare [[Radio quality]] for a different sensor with a tempting numerical score. [[Field protocol]] explains which reference to keep when an instrument is missing.

## A receiver sees two objects

Test whether the radio reports a heading in [[Two directions]]. Then grant perfect measurements to [[Anonymous motion]]. With two new entrants, even two clean tracks can lack a binding to a physical device. Trace [[Device identity]] to the displayed pair in [[Blur at the wall]].
