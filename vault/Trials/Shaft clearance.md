*Mechanics    /    Measured fixture, hypothetical handle*    ·    [[Three touches]]    ·    [[Sensor calibration]]

# Shaft clearance

Four reference points can constrain a transform while one of them is hard to reach. This study asks a specific question about the **nominal fixture in the external dataset**. Can a ball tip remain seated while its holder pivots freely up to a given tilt, in every azimuth?

![[fixture-clearance.svg]]

*Original 999,686-triangle STL from F. Salerno, [v2](https://doi.org/10.17632/jxww2xj2dr.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Orthographic Open3D projection, estimated seat centres and new collision calculations. This illustration is a render of the nominal mesh. None of the holder dimensions is a measurement of the published instruments.*

## Is the CAD a usable reference?

In the [binary mesh reader](../lab/experiments/metrology/seats.py), cast each triangular face centroid 2.5 mm along its normal. Dense votes near a common centre identify a concave seat. Fit spheres to the supporting vertices. The 39 clusters agree with three references and 36 numbered seats in Fig. 8. Binary STL carries no unit. The published 200 mm square base, 2.5 mm seat radius and 198 mm nominal reference spacing support millimetres. The mesh envelope including protrusions is 208 × 118.67 × 208 in the exported axes.

Use the reference triangle to place the model in the measured frame. A one-to-one assignment pairs the closest seat in every case. The worst pair is 1.122 mm apart and the nearest alternative is at least 20.42 mm away. The **36 test seats** give RMS 0.695 mm between the directed frames and 0.490 mm under a three-control rigid fit. A good sphere fit to the digital mesh says nothing about the accuracy of the manufactured part. [Seat map](../lab/results/TC-001/seats.csv) · [bounds](../lab/results/TC-001/bounds.csv).

Using nominal seats as scoring truth changes the stereo directed-frame RMS from 4.806 to 4.548 mm. The change goes the other way for the HoloLens setup, 3.350 to 3.402 mm. A mis-specified reference can **improve the apparent result**. [Paired sensitivity](../lab/results/TC-001/impact.csv).

## A direction is easier to clear than a shaft

Take the ball centre at the nominal divot centre. Exclude the contacting ball. Model a straight holder by the union of two capsules on the handle axis. The shaft spine runs from 2.5 to 40 mm at radius 1.25 mm, the grip spine from 48 to 130 mm at radius 10 mm. A capsule includes spherical end caps. The shaft and grip overlap. Tilt zero points out of the horizontal base along positive local Z.

At each seat sample vertical once, then 10° through 80° in 10° steps with azimuth every 5°. A line segment from the centre to 130 mm misses the fixture in 15,986 of 20,772 cases. Adding the complete holder leaves 11,087 clear, 9,639 blocked and 46 near the numerical boundary. These counts use a fixed grid with unequal solid-angle weights. The segment also ends short of the distal grip cap. [Open3D grid](../lab/results/TM-001/clear.csv) · [directions](../lab/results/TM-001/all.npz).

## Cover the angles between samples

For a surface point at distance $d$ and polar angle $β$, the closest possible contact angle for a capsule with radius $r$ and spine interval $[a,b]$ follows from the cosine rule. A point outside the swept radial band cannot contact the capsule. Otherwise,

$$
s = \operatorname{clip}(\sqrt{\max(0,d^2-r^2)},a,b),\qquad
θ_{\min}=\max\left(0,β-\arccos\frac{d^2+s^2-r^2}{2ds}\right).
$$

Apply the expression to a triangle centre for a contact witness, then enlarge $r$ by the farthest vertex distance to enclose the entire face. Tighten the lower bound with projections in the base plane and in 3D. Subdivide only faces still capable of setting the limit. The observed union brackets span at most 0.242°. This is numerical evidence with a small floating-point guard, without a manufacturing guarantee. [Bounds](../lab/results/TK-003/cones.csv) · [solver](../lab/experiments/metrology/cones.py).

| Extra radial margin | Four-seat sets clearing 10° | Selected by predicted error | HoloLens RMS | Stereo RMS |
|---:|---:|---|---:|---:|
| 0 mm | 1,820 | 9, 10, 21, 32 | 2.47 | 2.98 |
| 0.10 mm | 1,820 | 9, 10, 21, 32 | 2.47 | 2.98 |
| 0.25 mm | 330 | 9, 21, 28, 32 | 2.52 | 3.38 |
| 0.50 mm | 35 | 1, 9, 19, 28 | 2.90 | 3.27 |

*RMS in mm on the original independent 16-seat checks in [[Three touches]]. The margin expands each capsule radially. It is an assumption. The new holder did not collect these measurements. This table evaluates layout transfer using existing files.*

Without a clearance requirement the predicted multiplier was 1.063636. Replacing 27 with 21 increases it to 1.064021, a 0.036% cost. With no extra margin, only one candidate set clears 40°. None clears 50°. [Full tradeoff](../lab/results/TR-001/robust.csv) · [nominal](../lab/results/TK-003/choices.csv) · [[88 Change one seat]].

For a real fixture, measure radius and seating depth, tool-axis eccentricity, attachment compliance and remount. Verify signed clearance, pivot conditioning, finger access and optical visibility in the actual assembled pose. The static mesh has no hand, cable, load, deformation, friction or environmental occlusion.

[Select points and vary the cone](../lab/replay/index.html#fixture)   ·   [[97 A second solver in the browser|Independent solver checks]].
