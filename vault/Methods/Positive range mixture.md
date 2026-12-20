*Synthetic model comparison   /   New motion rate   ·   [[36 Bias mixture]]*

# When subtracting a bias helps

[[Correlated faults]] found a reversal when the corruption spread from one side of the room to all nine anchors. Is it better to retain several possible explanations of a radio packet? Try a group with a positive excess on **one station**, **one face**, **all nine** or **none**. Preserve uncertainty about which explanation fits. The answer depends on the shape and sign of the fault.

![[mixture-prior.svg]]

*Fig. M1 · Each point summarizes 256 simulated runs. The horizontal extent connects three policies. The last row deliberately violates the sign assumption. The right panel tests the 15-dimensional state at 3.49 s, separately from peak tip error. Overlap indicates similar values.*

## A conditional Gaussian calculation

For predicted residual vector $y$ and nominal innovation covariance $S$, suppose a group with indicator $g$ contributes $gb$. The scalar $b$ has a normal prior with mean parameter 0.16 m and width 0.09 m, truncated below zero. These are design choices. The null group uses $g=0$. Its prior probability is 0.65. Six faces share 0.20, nine single links share 0.10, and the all-link hypothesis has 0.05.

For each group write
$$
a=\tau^{-2}+g^TS^{-1}g,\quad
j=\mu/\tau^2+g^TS^{-1}y,\quad z=j/\sqrt a .
$$
Completing the square gives the log likelihood ratio relative to no bias,
$$
-\tfrac12\log(a\tau^2)+\tfrac12(z^2-\mu^2/\tau^2)
+\log\Phi(z)-\log\Phi(\mu/\tau).
$$
Combine with the prior and normalize. Using $\lambda=\phi(z)/\Phi(z)$, the conditional mean and variance of $b$ are $(z+\lambda)/\sqrt a$ and $[1-\lambda(z+\lambda)]/a$. Average the **first and second raw moments** of $gb$ across groups. Call the resulting mean and covariance $m,V$.

The state correction is $K(y-m)$. Add $KVK^T$ to the ordinary Joseph covariance before transporting the attitude error as in [[Square root ESKF]]. “Mean only” sets $V=0$ and thereby acts as if the correction were certain. The Gaussian approximation loses multimodality after each burst and the prior restarts next time. Physical occlusions have memory. Numerical integration checks one step. It cannot validate that temporal approximation.

## Try a motion the model has not seen

Increase the trajectory clock rate by 13%. A random interval now carries a half-sine excess peaking near 240 mm, with individual factors between 0.8 and 1.2. No parameter was estimated from these traces. The moving group switches faces every 400 ms. The scattered group uses four arbitrary anchors per draw. The signed stress reverses two of the four shifts.

| Shift | 3σ | Cauchy | Burst | Face | Mixture | Mixture passes |
|---|---:|---:|---:|---:|---:|---:|
| Clear | 32.94 | 32.19 | 32.85 | 32.95 | 32.38 | 14 |
| Moving | 51.41 | 46.47 | 53.66 | 40.66 | 38.44 | 5 |
| Four scattered | 57.89 | 53.16 | 46.57 | 50.76 | 73.71 | 0 |
| All nine | 85.48 | 58.89 | 43.95 | 113.44 | 33.48 | 11 |
| Two | 40.34 | 37.64 | 46.50 | 40.15 | 45.72 | 2 |
| Mixed signs | 59.59 | 56.30 | 54.63 | 60.32 | 93.05 | 0 |

The entries are medians of peak tip error in millimetres over 256 draws. The last column counts draws meeting the strict 20 mm maximum. For the moving group, dropping the face hypotheses raises 38.44 to 90.33 mm. The mean-only ablation gets 36.16 mm, but endpoint coverage falls from 91.8% to 89.5%. With a shared shift, discarding every flagged link even with true labels loses useful relative geometry. That label-assisted policy has a 43.81 mm median peak.

Relative to Cauchy, the mixture wins 223 times when all links shift, 47 times for four scattered links and only 3 times under sign reversal. A positive-bias rule is a candidate for a verified range protocol. A difference of two delayed arrivals can have either sign. Do not put this update on such an interface without changing the likelihood. Keep signed residuals and whole-burst controls.

[Model](../lab/src/mixture.py) · [Prior and seeds](../lab/results/mixture/design.json) · [Inputs](../lab/results/mixture/trials.npz) · [Outcomes](../lab/results/mixture/summary.csv) · [Paired intervals](../lab/results/mixture/paired.csv) · [Traces](../lab/results/mixture/envelope.csv) · [22-Selection](../lab/notebooks/22-Selection.ipynb)

**Boundary.** A positive prior on scalar residuals loses its interpretation for TDOA. Delays live on the paths before differencing. See the metal obstruction in [[Signed radio data]] and the exact null direction in [[Closure test]].
