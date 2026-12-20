*Optical pose  /  synthetic observations   ·   [[38 Common labels]]*

# Three pixels do not bound depth

For a projected length $\ell\simeq fL/Z$, an error $\delta\ell$ produces $|\delta Z|\simeq Z^2|\delta\ell|/(fL)$. This sensitivity grows with distance. A short projected marker array can fit well in an image and still miss the tip in 3D.

![[pose-screen.svg]]

*Left. One dot per eligible clean camera and time in the intervention window. Right. Independent post-filters retain positive marker depth and enforce 3 or 0.55 px vector RMS after either solver branch. The grey segment counts suppressed eligible results. [Full table](../lab/results/pnp/results.csv) · [Every camera input count](../lab/results/pnp/support.csv).*

## What the control actually uses

[D-POINT's solver](../lab/src/dpoint_solver.py) calls OpenCV VVS from the previous returned pose, accepts that refinement below 3 px RMS and otherwise falls back to SQPnP. The cold control always calls SQPnP. The function returns a success flag and vectors on fallback. The two extra gates here are independent diagnostics. Each solver keeps its own history and drops the prior if fewer than four centroids are available. Rejection for the score never alters the next prior.

Use [the same synthetic pixels](../lab/results/camera/centroids.npz) under the screen mask. At 100 Hz, swap one uniform or nearest pair in each eligible camera from 2 s through 2.99 s. There are **900** requested camera frames, **444** lack four points, **456** reach the solvers. These correlated camera frames represent 100 physical instants.

| Input to refinement and fallback | Refined | Fallback | Cold | Issued at 3 px | Tip >20 mm |
|---|---:|---:|---:|---:|---:|
| Clean | 454 | 0 | 2 | 456 | 326 |
| Random | 35 | 419 | 2 | 62 | 62 |
| Nearest | 97 | 357 | 2 | 100 | 100 |

Tightening the post-filter to 0.55 px removes every corrupted result and **none** of the 326 clean misses. Cold SQPnP alone misses 341 of 456 clean tips under the 3 px rule. All these results describe a solver fed with LEDs on a simulated rail. The original stylus uses printed marker corners, a separate shutter model and inertial fusion. See [[Sources]].

**Next comparison.** Separate the value of more pixels from the value of a second viewpoint in [[Eight image points]].
