*Geometry   /   Direction and orientation   ·   [[46 Is roll needed]]*

# What if rotation about the axis is invisible?

A signed direction and a known point on that line define a beam. With a coaxial, centred tip, rotating the housing around the line leaves the point and ray unchanged. The housing orientation is still unknown. Keep its validity separate. See [[Frames and units]] for the ideal tip and [[Runtime pose]] for component validity.

![[axial-roll.svg]]

*Fig. A2 · Ground truth relative to a zero-roll estimate. Body +Y points straight at a wall 5 m from the pivot. Empty markers are at 0°, solid ones at 180°. The dashed wall threshold is an exploratory 50 mm. The physical tip requirement remains 20 mm.*

## A mounting tolerance that matters

Use a tip 180 mm forward and $e$ mm to the right of the axis. Cant the beam toward local right by $\beta$. The centre of the body is fixed at a normal distance $D$ mm. Roll $\phi$ carries the tip and hit around circles. In wall $(X,Z)$ coordinates relative to the projected pivot,

$$
\begin{aligned}
r &= e+(D-180)\tan\beta,\\
h(\phi) &= r(\cos\phi,-\sin\phi),\\
\|h(\phi)-h(0)\| &= 2|r\sin(\phi/2)|.
\end{aligned}
$$

| Build | Tip difference at half turn | Direction change | Wall difference |
|---|---:|---:|---:|
| On axis | 0 mm | 0° | 0 mm |
| Tip offset 12 mm | 24 mm | 0° | 24 mm |
| Beam tilted 0.30° | 0 mm | 0.60° | 50.48 mm |
| Both toward +X | 24 mm | 0.60° | 74.48 mm |
| Tilt toward −X | 24 mm | 0.60° | 26.48 mm |

These are **pair separations**. An estimator allowed to choose the circle centre has a minimum worst-case miss of $|r|$. An estimator committed to one specific roll can miss by the full diameter. This distinction also matters in [[Two motions]]. At zero tip offset the largest cant for a 50 mm diameter at 5 m is 0.2972°. At 30° incidence the combined 74.48 mm above becomes 95.35 mm. At 44.8° the zero-roll ray misses the rectangle even though 483 of 721 alternative orientations hit it. No wall difference is assigned without a valid pair.

## A full local rank can still hide the wrong end

A single ideal magnetic dipole moment $m$ produces a field proportional to $(3vv^T-I)m/\rho^3$, where $v$ is the unit displacement and $\rho$ is the distance to the receiver. A turn about the moment leaves the field unchanged. Reversal flips the field sign. If each channel reports only magnitude, this second ambiguity survives even after a local direction has been estimated.

Three generic triaxial samples span 70 mm. At each of seven distances from 81 to 610 mm we differentiate all channel values against 1 mm translation and 0.1° right-rotation coordinates. A second step size checks the numerical result. One signed axis yields rank five in this arrangement. Two labelled, orthogonal signed axes yield six. Magnitudes from those same two axes retain **local rank six** while a half turn about either axis gives the same readings. That can reverse a forward ray into a backward one. Phase, asymmetric geometry, constrained motion or a separate observation must resolve the sign before drawing. See [[Window rank]] and [[Identity loss]].

## Where the evidence stops

[Salemi Parizi, Whitmire and Patel, 2019](../lab/reading/AuraRing-2019.md#page-16) reported means of 4.41 mm position and 4.65° direction for the iterative method on twelve retained participants. Two were excluded owing to optical reference loss. The distance range was 81–156 mm. A displacement visible in one channel at 125 mm (Fig. 17), a 1.5 mm per-session refinement (p. 24) and cross-user pose accuracy are different quantities. Fig. 19 uses optical wrist tracking for the global comparison. These results do not calibrate the 460–610 mm separation in [[One extra block]]. A [[Moving reference]] still needs registration.

**Inspect**   ·   [Raw samples](../lab/results/axis/roll.csv)   ·   [Invalid rays and limits](../lab/results/axis/limits.csv)   ·   [Field derivatives](../lab/results/axis/channels.csv)   ·   [Configuration](../lab/results/axis/scope.json)   ·   [Notebook](../lab/notebooks/26-Axis.ipynb)

[[47 A circle on the wall]] checks the [interactive version](https://romantrnt.github.io/object-tracking/#incidence) against the same rigid transforms.
