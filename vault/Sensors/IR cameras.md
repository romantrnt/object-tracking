*Optical sensing   /   Outside in*

# From an emitting point to a camera pixel

Each labelled LED sits at $l_j$ in the body. Its position in the room is $L_j=p+Rl_j$. A fixed camera at $a_i$ with world-to-camera rotation $C_i$ sees $s=C_i(L_j-a_i)$. Require $s_z>0$ before dividing by depth. In a lens with distortion operator $D$,

$$
(x',y')=D(s_x/s_z,s_y/s_z),\qquad
(u,v)=(f_x x'+c_x,f_y y'+c_y).
$$

The first two values are normalized. The second pair is in pixels with positive $v$ down. A camera intrinsics fit, a surveyed extrinsics fit, a marker identity decision and the rigid-body solve sit between a spot and a pose. Each can fail while a geometric ray is clear.

## Three levels of abstraction

1. The [room model](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/room.rs) checks whether **at least two** camera paths to a point are open and the emitters uncovered. It does not compute image coordinates.
2. [[Room and rays]] tests localization of a single identified point with noisy directions. A spread among views matters as much as the count.
3. The [four-stream study](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/chain.py) receives a pose directly. Its simulated noise is 4 mm and 0.18° per axis, captured at 50 Hz and delivered 10 ms later. A 125 Hz stream with deterministic error belongs to [[Fixed gain replay]].

## Which parts of the object are visible?

The [illustrative pattern](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/layout.mjs) gives eight axial percentages and azimuth angles. The [carriage model](../lab/results/mujoco/rail.xml) puts them on a radius of 21 mm about body Y. A grip covers an interval of that axis. Positions recorded for [601 poses](../lab/results/mujoco/rail-optics.npz) also permit per-marker checks against the screen.

A common 30 mm frame translation leaves internal line residuals intact and fails all 6,144 points in [[05 Four rays]]. Use independent control points. In a system combining [[Lighthouse]] and cameras, a shared room transform can move both pose streams together.

[Active marker documentation](https://docs.optitrack.com/virtual-reality/active-marker-tracking) · [OpenCV calibration model](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)

[[16 LED centroids]] tests the complete sequence from a shared lens fit to a wall hit.

For calibrated reconstruction from individual observations see [[Pixel reconstruction]]. Test a wrong correspondence in [[Identity loss]].

[[Grip coverage]] tests all 65 grip positions from the web interface on exactly these emitters.

[[One camera]] tests the short baseline of a handheld pattern. [[Eight image points]] trades one repeated view for a second line of sight at the same number of centroids.


A different lens and target test the optical assumptions in [[Printed border]].
