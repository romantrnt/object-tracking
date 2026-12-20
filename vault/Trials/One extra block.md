*Synthetic   /   64 paired draws   /   2.00 s   ·   [[42 Direction under cover]]*

# What does the extra block buy?

The primary system uses the room to track the object. When direct optics are covered, the [[IMU]] continues and nine [[UWB]] ranges arrive every 100 ms. Here the room can still see **one worn block** and the block can still measure the object. No head tracking is assumed. [[Moving reference]] defines the two factors. [[Two gyroscopes]] removes the room view of the block as well.

![[block-effect.svg]]

*Left, each dot is the median of 64 individual maximum wall distances. Right, subtract the corresponding baseline peak direction error within each draw. Bars show the central 95% interval from 20,000 paired bootstrap samples. The two panels answer different questions.*

## Equal correction times

Each additional path can deliver up to 50 effective corrections at 25 Hz, 20 ms late. Both optical streams to the object were absent at capture times 1.50 through 3.49 s. Direct controls deliberately keep a separate room line of sight. The controls require 4 mm and 0.18° per axis for each independent room fix. The link from the block adds 5 mm and 0.50° per axis. These are design variables. There is no claim that an actual device provides this noise or availability.

| Surviving measurement | Angle of ray (°) | Tip (mm) | Wall (mm) | Tip ≤20 / 64 | Wall ≤50 / 64 |
|---|---:|---:|---:|---:|---:|
| IMU + room radio | 0.200 | 32.56 | 35.81 | 3 | 57 |
| Direct attitude | 0.106 | 28.82 | 25.51 | 10 | 62 |
| Direct pose | 0.109 | 5.59 | 10.89 | 64 | 64 |
| Block attitude | 0.173 | 31.96 | 32.57 | 6 | 64 |
| Block position | 0.187 | 8.01 | 18.54 | 64 | 63 |
| Block pose | 0.172 | 7.78 | 16.72 | 64 | 64 |
| Attitude with 0.5° mount error | 0.465 | 31.71 | 51.98 | 6 | 27 |
| Pose with 30 mm frame shift | 0.173 | 42.45 | 43.10 | 0 | 53 |
| Block pose for first second only | 0.171 | 20.88 | 24.92 | 27 | 63 |

Each distance and angle is a median of peaks. Both counts require all 200 samples within their respective limits. Every ray intersected the finite wall on this particular motion. These are continuous diagnostic estimates with **zero suppression**. Real stroke eligibility also needs [[Release rule]]. See [all 24 cases](../lab/results/block/summary.csv), [individual trials](../lab/results/block/trials.csv) and [paired differences](../lab/results/block/contrasts.csv).

## Angular rate and bias

The added attitude measurement reduced the final median norm of gyro bias error from 0.0983 to 0.0797°/s. The RMS of the corrected three-axis rate changed from 0.5996 to 0.5979°/s. Subtracting a slowly varying bias leaves the high-frequency sample noise. The full rotation peak changed from 0.238° to 0.204°. The ray ignores axial roll. On 40 of the 64 draws the ray direction improved.

The corresponding **paired** change in maximum wall distance was −4.15 mm [−6.11, −3.13]. Tip change was −1.43 mm [−2.52, −0.20]. The small effect on tip does little for the strict maximum. The much larger change with a full block pose comes chiefly from position. [Time series](../lab/results/block/timeline.csv) · [[Surface geometry]].

## The cost of a second frame

For $T_{WH}=T_{WB}T_{BH}$, let $B=R_{WB}$, $A=R_{BH}$ and $h=p_{BH}$. Use additive translation and right angular perturbations. With inputs $(p_{WB},\theta_B,h,\theta_H)$ the Jacobian is

$$J=\begin{bmatrix}
I&-B[h]_\times&B&0\\
0&A^\mathsf T&0&I
\end{bmatrix}.$$

Use $J\Sigma J^\mathsf T$, including the translation–rotation term. Two separate 6D inputs go into each complete pose update. A direct room path uses one. This matches **update opportunities**, not number of physical measurements, visibility, monetary cost, power or bandwidth. The 25 Hz correction raises extra prediction steps from 102 to 202 over the gap. A 60 ms aligned delay raises them to 396, while the median peak tip remains 8.29 mm. By comparison, a 10 ms error between factors raises it to 17.29 mm.

**Choice.** First test an independent direct sightline with the same useful availability. Prototype a local link when there is evidence that it survives a different set of interruptions. Measure the actual distribution of reach, clock error and remount offset. A shared optical mask cancelled the entire benefit of registered poses. See [[Sensor diversity]] and [[Field protocol]].

[Notebook 25](../lab/notebooks/25-Block.ipynb) · [Raw captured factors](../lab/results/block/registered_pose-log.npz) · [Rerun](../lab/results/rerun/block.rrd) · [Estimator](../lab/src/block.py).
