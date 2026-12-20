*Object Tracking  /  Target geometry*   ·   [[24 Surface survey]]

# The ray has to reach the right surface

For a plane, a scalar depth solves the intersection. For a general wall, preserve the origin $p$, normalize the pointing direction $d$ and solve for the first positive $s$ such that $q=p+sd$ lies on the wall. A closer obstacle invalidates the stroke even when the tip is perfectly tracked. An occluded camera and an occluded target are separate events.

## One reproducible counterexample

Take the bounded wall from [[Room and rays]] and displace its depth in metres according to

$$
Y(X,Z)=10+0.018(X-5)-0.011(Z-1.5)
+0.050\sin(\pi X/10)\sin(\pi Z/3).
$$

The equation uses numerical coordinates in metres. A synthetic survey uses 21 × 7 vertices, two triangles per cell and independent $1.8$ mm standard deviation in Y. Its accuracy is a chosen input. X and Z have zero uncertainty. The mesh in [Open3D](../lab/src/surface.py) is saved, read back and intersected on the CPU. A separate reference solves $p_y+sd_y-Y(p_x+sd_x,p_z+sd_z)=0$ by 56 bisections. [Notebook 12](../lab/notebooks/12-Surface.ipynb) checks the roots with Brent’s method.

![[panel.svg]]

*Fig. S1 · One reference pose sequence, three target models. Darker survey colours encode signed depth. All 6,001 hits remain inside the nominal XZ rectangle.*

| Target model | P95 XZ, mm | Peak XZ, mm | P95 3D, mm |
|---|---:|---:|---:|
| Nominal plane | 61.307 | 73.548 | 95.644 |
| 160 × 48 exact cells | 0.011 | 0.020 | 0.026 |
| 20 × 6 surveyed cells | 1.312 | 2.108 | 2.959 |

XZ measures the error of the coordinates delivered to a flat image. 3D measures Euclidean separation in the room. Neither measures geodesic distance along the wall. Quantiles describe this path, with repeated samples near turns. A detailed mesh can reduce an error that [[Square root ESKF]] cannot observe.

## A second surface

Insert an opaque rectangle at $Y=8$ m spanning $X\in[4.25,5.20]$ and $Z\in[0,1.85]$ m. Select the first primitive hit and require the target geometry ID. The accepted count falls to **5,096**. A ray parallel to the wall, pointing away or landing outside its surface also suppresses output. A later point starts a new segment under the [[Release rule]].

For a real installation, tie the wall survey to the same control points as the [[Sensor calibration]], reserve independent checkpoints and record both registration error and local curvature. Apply the [[Field protocol]] to the mapped strokes and report rejected frames.

[Target mesh](../lab/results/surface/survey-mesh.ply) · [Dense control](../lab/results/surface/analytic-mesh.ply) · [Input vertices](../lab/results/surface/survey-points.csv) · [Errors](../lab/results/surface/residuals.csv) · [Audit](../lab/results/surface/audit.json) · [RaycastingScene](https://www.open3d.org/docs/release/python_api/open3d.t.geometry.RaycastingScene.html)

An invalid hit has to close the output segment, as tested in [[OSC receiver]].
