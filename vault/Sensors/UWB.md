*Radio ranging   /   One antenna on the wand*

# A range ends at the antenna

Let $s=p+R\ell$ be the tag in room coordinates. For station $a_i$ the synthetic observable is

$$
z_i=\|s-a_i\|+b_i+\nu_i,\qquad
\ell=(0,-0.08,0)^T\ \mathrm m.
$$

The tag-to-tip baseline is 260 mm. Nine simultaneous distances still describe one 3D point. The exact 45.32 mm ambiguity in [[Room and rays]] explains why the [[IMU]] and angular observations remain useful.

## Three radio inputs in the same research

| Experiment | Reported quantity | Uncertainty assumption |
|---|---|---|
| Static survey | Dimensionless range amplification | Multiply by a chosen range deviation, 80 mm in the source illustration |
| [[Fixed gain replay]] | Already solved XYZ correction at the tip | 105 mm sinusoid amplitude per axis with phase offsets |
| [[Square root ESKF]] | Nine individual tag ranges | 60 mm standard deviation, plus an optional positive offset on N1 and N5 |

The navigation test admits range packets during the imposed optical gap only. Bursts span 10 Hz with no offset in the synchronous experiment and a 50 ms delivery delay in [[Delayed fusion]]. A real schedule could serialize the ranges, starve another tag or mix clocks within a burst. Record individual timestamps in that case.

## A measurement can hurt

A large positive range residual may flag a reflected or obstructed path. A smaller persistent offset can instead move the estimate enough that subsequent residuals appear plausible. See [[Weak bias]] for the paired sweep and [first-draw innovations](../lab/results/chain/gate-innovations.csv) for the large-fault control.

The estimator receives distances. No antenna delays, channel impulse response or packet-level ranging protocol was measured here. Source context includes [Qorvo DW3110](https://www.qorvo.com/products/p/DW3110) and [UTrack3D](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf). Keep the hardware and paper figures separate from these synthetic assumptions.

[[Sensor calibration]] measures the ambiguity between anchor position and a range offset.

[[Two motions]] keeps every range and both reported inertial signals identical. [[Window rank]] measures the weaker ambiguity in excited trajectories.

An event-level check uses [62 public recordings](../lab/results/radio-data/by-file.csv). In [[Radio quality]], high scores select two different setups and no horizontal successes at 20 mm. The original threshold sweep remains descriptive.

## Change the observation before the gate

A later arrival makes a single path length larger. If the delayed anchor is subtracted in a range difference, that same delay drives the observation down. Read [[Signed radio data]] before transferring the assumptions in [[Positive range mixture]]. [[Closure test]] shows how several bad links can agree in a complete cycle.

[[Path order]] reconstructs radio position from phase changes on real tabletop data. A good match to the reference path can hide the wrong time.

[[Phase continuity]] counts integer ambiguities at each return and tests what happens when a path estimate leaves the desk.

**Two transmitters.** [[Shared radio]] reconstructs transactions from both endpoints. It tests how many absolute updates actually fit between two optical observations.
