*Synthetic   /   two attitudes, two biases   ·   [[42 Direction under cover]]*

# Both references move

A local angle $A=R_B^\mathsf T R_H$ is still available after the camera loses the moving block. The direct path to the object is already dark. Estimates of both room attitudes survive as uncertain initial conditions. The room's radio ranges remain available to the object in the main comparison. The block contributes a gyro and an independent 25 Hz relative attitude. There is no local position correction in this experiment.

![[coast.svg]]

*Pointwise medians over the same 64 draws. The red curve assumes smaller prior errors than were generated. The time series starts when the direct optics disappear. The median of within-trial peaks is a different statistic.*

## What is jointly estimated?

Extend the object's [[Square root ESKF|15 error components]] with the block's right rotation error and gyro bias. Propagate with a second measured angular rate and independent noise. For a small displacement,

$$\log(\hat A^\mathsf T A)\simeq\delta\theta_H-\hat A^\mathsf T\delta\theta_B.$$

After a local update the two estimates are correlated. Preserve the cross terms in the Joseph correction, propagate both attitudes and reset both tangent covariances. At the first output deadline the last pre-gap optical packet from tick 148 has arrived. The second attitude prior refers to tick 149. Local readings arrive two ticks late. Radio packets arrive five ticks late. Replay both from capture time.

For ideal differentiable relative rotations, $[\omega_H-A^\mathsf T\omega_B]_\times=A^\mathsf T\dot A$. The stacked constant-bias matrix $[I,-A^\mathsf T]$ has rank 3 with a fixed relative rotation, 5 for a single-axis sweep and 6 on this trajectory. The smallest singular value was 1.204 on the moving path. This calculation assumes noiseless relative derivatives. It does not prove nonlinear observability of the whole state. A common global yaw can still rotate both attitudes. [[Moving reference]] explains the remaining freedom.

## An informative prior and a misleading one

| Block prior, SD per axis | Wall peak (mm) | Direction (°) | Final bias (°/s) | Mean hand NEES |
|---|---:|---:|---:|---:|
| No local update | 35.81 | 0.200 | 0.098 | 14.37 |
| Independent room fixes remain | 32.57 | 0.173 | 0.080 | 14.25 |
| 0.10°, 0.05°/s | 32.76 | 0.175 | 0.086 | 14.40 |
| 0.50°, 0.25°/s | 34.42 | 0.201 | 0.101 | 14.49 |
| 1.00°, 0.50°/s | 36.07 | 0.207 | 0.102 | 14.48 |
| True 0.50°, 0.25°/s, assumed 0.01°, 0.005°/s | 64.58 | 0.489 | 0.242 | 69.45 |

Position and direction columns give medians of per-draw maxima. The final gyro column is the median norm of bias error. NEES uses the **15-dimensional hand marginal**, scored once per independent draw at 3.49 s. The 21-state covariance remained positive definite at the five saved checkpoints in all nine cases. Positive definiteness alone cannot detect an overconfident prior.

With a tight prior the paired median wall change was −2.19 mm [−4.35, −0.35]. For the looser prior it was +0.63 mm [−0.53, +1.34]. Comparing group medians alone would hide this reversal. The interval for **direction** with the tight prior includes zero. Neither optical comparison assumes a fully unlocalized block supplies a room reference. With both room priors absent a purely relative sensor can report relative coordinates and should withhold room output. [[One extra block]] tests the stronger condition of fresh external registration.

[Local design and rank](../lab/results/block/coast-design.json) · [Code](../lab/src/carried.py) · [Joint traces](../lab/results/block/coast.npz) · [Draws](../lab/results/block/coast-trials.csv) · [Paired intervals](../lab/results/block/coast-contrasts.csv) · [[Window rank]].
