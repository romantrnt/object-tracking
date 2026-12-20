*Observability   /   Finite-window experiment   ·   [[32 Opposite turns]]*

# When does motion reveal attitude?

An off-centre tag has angular sensitivity. At one instant, a body translation can exactly cancel it. In a sequence of samples, the dynamics and chosen excitation can remove some of that freedom. [[Two motions]] gives an exact case where the ambiguity remains.

## Information in a sequence

For $s=p+Rr$, define $u_i=(s-a_i)/\|s-a_i\|$. A range perturbation in the right-error convention is

$$
\delta z_i=u_i^T(\delta p-R[r]_\times\delta\theta+R\delta r).
$$

Index state errors as position, velocity, right angle, accelerometer bias and gyro bias, each with three components. Append $\delta r$ only when estimating the arm. For known inertial inputs propagate the error transition $\Phi_{k0}=F_{k-1}\cdots F_0$ every 10 ms as in [[Square root ESKF]]. At each range time stack the rows $H_k\Phi_{k0}D/\sigma_r$. There are no priors, process-noise rows or optical updates in this sensitivity test.

The scale matrix $D$ uses 20 mm, 20 mm/s, 1°, 0.020 m/s², 0.003 rad/s and optionally 5 mm for the arm. Use 60 mm independent range deviation, nine scalar ranges per epoch at 20 Hz including both endpoints. Positions and lever arms are in metres internally. Reassign anchor indices cyclically when sharing the same count across tags. The baseline pair is 160 mm along body Y. A third tag sits 22 mm off that line. These are geometry controls without package, emission schedule or antenna guarantees.

![[window-modes.svg]]

*Fig. A2 · A, 369 ranges over two seconds. The left panel clips very small singular values for display. B, the same three-axis trajectory, with two deliberate exceptions to the base conditions. The 4 Hz control uses 81 ranges. The low-noise control uses one tenth the standard deviation. Grey gives numerical rank and blue counts singular values of at least one.*

| Two-second input | Centred | 80 mm offset | Free lever, /18 | Two tags | Three tags |
|---|---:|---:|---:|---:|---:|
| Rest | 11 | 11 | 11 | 14 | 15 |
| Uniform velocity | 11 | 11 | 11 | 14 | 15 |
| Varying X acceleration | 14 | 14 | 14 | 15 | 15 |
| Varying yaw rate | 13 | 15 | 16 | 15 | 15 |
| Multiple axes | 15 | 15 | 18 | 15 | 15 |

Rank is relative to the largest singular value at $10^{-8}$. The [table](../lab/results/ambiguity/window.csv) includes $10^{-6}$ and $10^{-10}$ checks. A full rank of 15 in a turning trajectory still has condition number **13,203** and only **6** singular values above one. The rich trajectory improves this condition number to **2,646**. Allowing a free arm raises it to **7,621**.

For the rich single-tag case, a scaled initial yaw column has residual norm **0.0996** after projection away from the other columns. The gyro-Z bias column similarly leaves **0.0157**. These are sensitivity ratios under a stipulated noise model. One is a convenient diagnostic scale rather than a decision threshold. A nonzero singular value is insufficient to guarantee stable estimation. This calculation is local to a discrete path and does not prove global nonlinear observability or bound performance under time-correlated NLOS.

[Source](../lab/src/sensitivity.py) · [Assumptions and scales](../lab/results/ambiguity/assumptions.json) · [Matrices and inputs](../lab/results/ambiguity/window.npz) · [[Sensor diversity]] · [[Pivot fit]] · [[Sweep observability]]

For a second independently moving inertial frame, [[Two gyroscopes]] builds the six-column relative bias matrix. Its rank changes from three through five to six as the rotation axes vary.
