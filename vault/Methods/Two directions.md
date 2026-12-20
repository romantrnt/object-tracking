*Geometry    /    BR-001    ·    [[Window rank]]    ·    [[Room and rays]]    ·    [[Sources#Directions and reflections]]*

# The missing rotation

A time of flight fixes a distance. A bearing at the room receiver fixes a line. Together they can fix the instrument's position. A reciprocal bearing observed on the instrument tells us which body direction lies along that line. **The instrument can still twist around it.**

![[twist.svg]]

## Direct paths

Set $R$ from body to room, $p$ at the exact phase centre, $a$ at a surveyed access point and $u=(p-a)/\|p-a\|$. In the sign convention of [Chi et al., eq. 20](../lab/reading/Wi-Drone-2022.md#page-7), the direction pair is $(-u,R^\top u)$ and the ideal delay at either end is $\|p-a\|/c$. For every $\phi$,

$$
R_\phi = \exp(\phi[u]_\times)R,\qquad R_\phi^\top u = R^\top u.
$$

The cross-covariance of one vector pair has rank one. A numeric solution can choose the shortest rotation. That choice has no measurement of the residual twist. [Markley, pp. 1–4](../lab/reading/Markley-1999.md#page-1) establishes the same ambiguity in a general frame. The paper uses the transpose convention.

**Exact check.** Put $p=(5,5,1.5)$ m below $a=(5,5,2.9)$ m. The tip and ray lie on body $+Y$. Two stationary headings of ±1° have equal range, both bearings, gyroscope output and specific force. Even the 180 mm tip shifts only **6.283 mm** between them. On the plane $y=10$ m the two hits are **174.551 mm** apart. A shared prediction cannot be within 50 mm of both. Rotating about the beam itself would preserve that beam. See [121 exact headings](../lab/results/BR-001/family.csv).

## Spend four directions

Observe each of two known non-collinear room directions twice. Align body measurements with the room vectors by equal-weight Wahba least squares. Use 8,192 paired yaw draws over ±10°, seed 610728. Each reading has independent Gaussian tangent noise per axis, then unit normalization. The lower eigenvalue of $\sum_i(I-u_i u_i^\top)$ is $2(1-|\cos\alpha|)$ for this four-read design. Opposite directions fail as completely as repeated ones.

|Separation|P95 attitude|P95 tip|P95 wall|Passes / 8,192|
|---:|---:|---:|---:|---:|
|0°|withheld|—|—|0|
|2°|11.13°|34.90 mm|996.72 mm|659|
|30°|0.76°|2.37 mm|66.28 mm|7,000|
|45°|0.53°|1.64 mm|45.74 mm|7,934|
|90°|0.37°|1.09 mm|30.32 mm|8,191|

The table uses 0.2° synthetic noise. The centre and survey are exact. A failed wall intersection receives infinite error. At 90°, a 0.2° common mounting rotation lifts wall P95 to 41.01 mm. Increasing independent noise to 1° gives 151.66 mm without that fault. These are angular requirements conditional on the stated geometry. [All directions](../lab/results/BR-001/bearings.csv) · [Draws](../lab/results/BR-001/draws.csv.gz). This is the angular counterpart of [[Sensor diversity]].

## Gravity has conditions

An accelerometer supplies $R^\top(a_\mathrm{lin}-g)$ before bias and noise. At rest it can provide a second direction for a horizontal radio bearing. On the axial example above it repeats the vertical line. For a horizontal $+Y$ bearing and acceleration $1.5$ m/s² along $+X$, interpreting specific force as vertical tilts the fit by $\beta=\arctan(1.5/9.80665)$. At zero yaw that tilt is entirely roll about the beam. At yaw $\theta$ the same error moves the hit by

$$
2D\,|\tan\theta|\,\sin(\beta/2), \qquad D=5\ {\rm m}.
$$

At 10° yaw this is **133.687 mm**. A separate direct rotation check covers 324 combinations. With noisy bearings and random yaw, wall P95 rises from 26.60 to 128.70 mm. [Closed form versus numerical](../lab/results/PL-013/acceleration.csv). Use [[Two gyroscopes]] for the separate body-reference question.

## Where extra radio information enters

[Wi-Drone](../lab/reading/Wi-Drone-2022.md#page-6) includes a temporal prior and phase increments across antennas and resolved paths. Its active flying receiver carries 12 antennas on four AR9580 cards. The authors report 26.1 cm mean position error, 3.8° mean rotation error and 52.34 ms mean processing latency in controlled indoor flight against OptiTrack. The single-AP result (32.2 cm and 5.2°) includes their full method. The rank-one example isolates just the instantaneous direct term.

Linearize their relative constraint about a known attitude. For each antenna offset $r_k$ and path difference $n_l-n_0$, one row is

$$
\frac{2\pi}{\lambda}(n_l-n_0)^\top[I\; -[r_k]_\times].
$$

[Jacobian and sensitivity](../lab/results/BR-001/phase.csv). With five distinct reflected directions chosen as $±X,±Z,-Y$ relative to a direct $+Y$ path, the ranks are 3 for one phase centre, 5 for a collinear triple and 6 for a four-corner square. Keeping the square but flattening every path into a level plane gives rank 5. Assume 5.8 GHz, known paths, local unwrapped increments, independent 0.05 rad errors on the individual path increments. Subtraction of one common direct term per antenna gives covariance $\sigma^2(I+\mathbf{1}\mathbf{1}^\top)$ across the differences. For radii 10, 30 and 60 mm the linearized 5 m wall RMS from one relative update is 145.4, 48.5 and 24.2 mm. At 30 mm ignoring correlation at unchanged marginal variance predicts 34.3 mm.

These are optimistic local increments. A full rank **change** does not establish the starting pose. A compact array, wrapping, blockage and path switching require their own measurements. Compare [[Phase continuity]] and [[Anonymous motion]].
