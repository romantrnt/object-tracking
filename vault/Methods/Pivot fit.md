*Calibration   /   Mechanical baseline*

# Finding a point that does not move

The tracker reports $p_i,R_i$ while a fixture constrains the tip to a single unknown world point $c$. The unknown body offset $r$ satisfies $p_i+R_i r=c$. Centre over the training samples and stack

$$
(R_i-\bar R)r=\bar p-p_i.
$$

Solve by least squares, then set $c=\bar p+\bar Rr$. The matrix mean need not be a rotation. Centring removes a shared linear nuisance variable exactly.

![[pivot-fit.svg]]

*Fig. P1 · One point per draw, 96 paired draws. Left, RMS distance to the fitted pivot on 400 noisy poses. Right, on a log scale, the P95 distance on 601 different ideal poses of the three-axis fixture. Bars are medians.*

A yaw-only hinge leaves $(R_i-\bar R)e_z=0$. A vertical error in the lever can be absorbed by moving the estimated pivot. Rotation noise makes the measured matrix numerically full rank even for a deficient motion. In the narrow control all relative rotation vectors are reduced to 4% of their size. It has full rank and a modest condition ratio, yet every singular value is small. A ratio alone misses inadequate excursion.

| Training motion | Exact rank | Median lever error | Median held-out P95 |
|---|---:|---:|---:|
| Yaw only | 2 | 7.11 mm | 11.12 mm |
| Narrow | 3 | 2.36 mm | 2.45 mm |
| Full cradle | 3 | 0.058 mm | 0.060 mm |

*Seed 23430. Each training position has 0.4 mm noise per axis and a right-rotation error of 0.08° per axis. The test output deliberately excludes further sensing noise. The small synthetic values isolate calibration uncertainty.*

## The rig

Three rings of radii 470, 430 and 390 mm share the pivot. They move about Z, then X, then Y. Joint stiffnesses are 0.43, 0.65 and 0.31 N m/rad. The 220 g wand and its counterweight start from neutral while the springs start displaced. There is no commanded motion during the 10 s integration. The visual hoops are segmented capsules. Contact forces are disabled. Loads, mount compliance and bearing play would need independent checks on hardware.

For this calibration experiment only the body lever to the pivot is $(3.2,179,1.7)$ mm. The standard [[Frames and units]] model uses $(0,180,0)$ mm. Do not transfer either lever silently to another run.

[Cradle MJCF](../lab/results/mujoco/cradle.xml) · [Calibration source](../lab/src/gimbal.py) · [Draws](../lab/results/calibration/pivot-trials.csv) · [Octave input](../lab/results/calibration/octave-input.csv) · [Residuals](../lab/results/calibration/crosscheck.json) · [Recording](../lab/results/rerun/cradle.rrd) · [[18 Pivot calibration]] · [[Sensor calibration]]
