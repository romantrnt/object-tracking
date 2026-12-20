*Object Tracking  /  Geometry*   ·   [[Study design]]   ·   [[Lab Notebook]]

# Four cameras can mean two different things

Install four devices once, or choose four observations at each position from a room with nine devices. The latter can improve the estimate without increasing the number of rays processed. Its installation budget is larger.

## Room coordinates

The wall occupies $Y=10$ m. In the floor plan $+X$ goes right and $+Y$ points to the wall. $+Z$ is up. N1 through N4 sit at $(0.6,0.6)$, $(9.4,0.6)$, $(9.4,9.4)$ and $(0.6,9.4)$ m at $Z=2.75$ m. N5 through N8 repeat those XY positions at 0.65 m. N9 hangs at $(5,5,2.9)$ m. They are candidate sites. A bearing and a time-of-flight range have different sensitivities even when their origins coincide.

![[room-slice.svg]]

*Fig. G1 · Local point sensitivity at Z = 1.50 m, with 1 mrad tangent noise and a common colour scale. White circles are the mounts seen from above. Paired heights overlap in plan. The screen is 6 m wide, 70 mm thick and 2.4 m high at Y = 3.4 m. The dark strip marks its footprint.*

For a point $x$ seen from $a_i$, let $r_i=\|x-a_i\|$ and $u_i=(x-a_i)/r_i$. Differentiate once.

$$
D_x u_i=\frac{I-u_iu_i^T}{r_i},\qquad D_x r_i=u_i^T.
$$

One camera constrains two transverse components. A range constrains the radial component. Under independent equal tangent noise $\sigma_\alpha$, the local bearing information is

$$
F=\sigma_\alpha^{-2}\sum_{i\in V}\frac{I-u_iu_i^T}{r_i^2},\qquad
b=\sqrt{\operatorname{tr}F^{-1}}.
$$

The value $b$ is a local RMS lower bound for an unbiased estimate under this model. A singular matrix has no finite 3D bound. The analogous range quantity uses $\sum u_i u_i^T$ with unit range noise. Its square-root trace is a dimensionless amplification factor. Multiply by the assumed range deviation to recover a length.

| Installed sites | Open, mm | Screen, mm | Range factor |
|---|---:|---:|---:|
| Upper four | 8.26 | 11.67 | 23.28 |
| Upper and centre | 5.92 | 9.12 | 20.06 |
| Two tiers | 5.46 | 7.95 | 2.09 |
| Both and centre | 4.41 | 6.35 | 1.81 |

*Spatial P95 of the bound on a 0.25 m grid. Open and range columns use 19,200 centres. The screen excludes 240 in its volume. For this geometric calculation an opaque screen removes intersecting bearings. Radio range factors ignore obstruction. Bias is tested separately.*

The source clips segments against three slabs. I used the separating axes of a segment and a box. All 45 quantized maps and 30 numeric summaries agree at source precision. One redesign moves N9 to $(5,3,2.9)$ m. Screen P95 falls from 6.35 to 6.29 mm. Reflecting the screen about $Y=5$ raises the shifted design to 6.84 mm. The centre wins the minimax test across these two obstacles on the specified 25-point candidate lattice.

## A test with noisy directions

Seed 11623 generates 32 draws at each of 192 locations. A 50 mm per-axis prior ranks the 126 possible four-camera groups before the noisy measurements arrive. The reconstruction solves stacked cross-product equations by SVD. The [notebook](../lab/notebooks/02-Geometry.ipynb) checks the equivalent normal equations independently.

![[bearing-trials.svg]]

*Fig. G2 · Unobstructed points with the same noise per camera. The red series shifts every camera origin 30 mm in X during reconstruction. The vertical rule marks the 20 mm distance used as a diagnostic for points.*

Upper four give **12.06 mm** pooled P95. Selecting four gives **7.97 mm** and using all nine gives **6.47 mm**. The change in P95 paired within each draw has median −4.16 mm and bootstrap interval [−4.42, −3.94] mm. This experiment does not estimate orientation.

A fixed subset N1, N4, N8, N9 chosen using only western locations scores 8.9 mm in the west and **18.2 mm** in the east. Selecting a fixed group on a spatial checkerboard instead chooses N5, N6, N8, N9. Its complementary cells yield 11.39 mm P95 but nine failures above 20 mm. The upper four give 12.07 mm there with only four failures. Optimizing a percentile and protecting a maximum can rank layouts differently.

## Two ambiguities

Upper ranges cannot distinguish a tag at $(4,4,2.55)$ m from one at $(4,4,2.95)$ m. Both points fit within the room and reflect through the upper plane. On that plane the instantaneous range Jacobian has rank two.

Even with nine well-distributed anchors a single tag only locates one point. Rotate the body by 10° around the fixed tag at $(5,3.92,1.5)$ m. Every range stays exactly the same while the 260 mm tag-to-tip arm moves the tip by $2(260)\sin(5^\circ)=45.32$ mm. A rigid pose from one, two, then three non-collinear identified 3D points has local ranks 3, 5, 6. These are instantaneous results. Dynamics, prior information and time-varying excitation can change what is inferable over an interval.

## Evidence

[Source geometry](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/survey.py) · [Source rays](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/rays.py) · [Reconstruction](../lab/src/geometry.py) · [Controls](../lab/src/challenges.py)  
[Bounds](../lab/results/geometry/bounds.csv) · [Slice arrays](../lab/results/geometry/grid.npz) · [Ceiling sweep](../lab/results/geometry/ceiling.csv) · [Noisy rays](../lab/results/geometry/rays.npz) · [P95](../lab/results/geometry/rays.csv) · [Holdout](../lab/results/geometry/balanced.json) · [Rank tests](../lab/results/geometry/observability.json)

[[05 Four rays]]   ·   [[06 State test]]   ·   [[Start Here]]

The bounded plane above is a test fixture. A tilted, bowed or partly blocked target is examined in [[Surface geometry]].

[[Two motions]] extends the single-point ambiguity through time. [[Window rank]] shows how a different motion changes local information.
