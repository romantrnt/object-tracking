*Object Tracking   /   Incoming optical path*   ·   [[26 Receiver timing]]

# From crossing time to a rigid pose

A rotating optical plane intersects a receiver at a particular instant. Treating that event as an angle is a useful abstraction. The [Bitcraze positioning note](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/lighthouse/positioning_methods/) describes both plane constraints and crossing beams. The following geometry and all numerical assumptions belong to this experiment. It has no device-specific timing decoder.

## Event model

Aim the four upper mounts at the centre of [[Room and rays]]. Give each station a unit forward axis $f$, a transverse axis $e$ and a reference instant $t_0$ for each plane. For station $a$ and body-fixed receptor $l$, let $b(t)=p(t)+R(t)l-a$. A crossing satisfies

$$
\Omega(t-t_0)=\operatorname{atan2}(e^Tb(t), f^Tb(t)).
$$

The two planes use horizontal and vertical transverse axes. Set $\Omega=100\pi$ rad/s. Across stations the reference times are −7, −5, −3 and −1 ms from frame centre for H, and 8 ms later for V. Solve the implicit timing equation on the 1 ms interpolated rail. Add independent Gaussian timing noise of 0.5 µs. Each 20 ms frame reports a pose at its centre **after** the events arrive. There is a wait of up to 10 ms even without processing and transport.

Three rings at −140, 0 and +140 mm carry four radial receivers apiece at 21 mm radius. A receiver needs an outward cosine above 0.15 and an unobstructed segment. Hiding a ring changes its own incoming events. A separate mask governs the LEDs in [[Grip coverage]].

![[sweeps.svg]]

*Fig. L1 · Left, horizontal and vertical crossings. Tick marks indicate the nominal plane times. Offsets within a row separate the receptor labels. Right, P95 over windows. A red rule marks 20 mm. Weakest-axis uncertainty is a local linearized scale. The other two series are actual simulated errors among finite results.*

## Local solution and a diagnostic

Use a noisy initial pose, 10 mm and 20 mrad per component. It seeds the solver without adding a residual. Perturb separate velocity and angular-rate priors by 40 mm/s and 20 mrad/s per component. Over the short window transport each receptor by $p+v\Delta t+R\exp([\omega]_\times\Delta t)l$. The grouped control sets $\Delta t=0$ for transport only. Ground-truth rates plus noise define the prior in this idealized test.

Eight Gauss–Newton updates use the angular residual with corrections in $[\delta p,0.18\,\delta\theta]$. The scale puts both increments in metres. Require rank six at relative tolerance $10^{-8}$ and a final proposed step below 10 µm. The finite-difference comparison of the six derivative columns has maximum discrepancy below $1.4\times10^{-10}$.

If $s_{\min}$ is the smallest singular value of that scaled Jacobian, the linearized weakest-axis deviation from timing noise alone is $\Omega\sigma_t/s_{\min}$. This neglects survey error, velocity error, masking changes and phase offsets. The **post hoc** cutoff of 10 mm illustrates the distinction between rank and precision. It needs validation on an unseen trajectory.

| 300 windows | Converged | Tip ≤20 | Wall ≤20 | Tip P95, mm |
|---|---:|---:|---:|---:|
| Four open, timed | 300 | 300 | 215 | 1.36 |
| Same, grouped | 300 | 300 | 169 | 5.08 |
| Screen, N3 and N4 visible | 300 | 300 | 133 | 1.96 |
| N1 and N3 installed, screen | 279 | 21 | 9 | 302.27 |
| Screen, N3 offset +4 µs | 300 | 300 | 9 | 10.69 |
| After independent calibration | 300 | 300 | 132 | 1.93 |
| Screen, rear ring alone | 199 | 15 | 0 | 179.37 |
| Fully covered | 0 | 0 | 0 | — |

These counts precede the weakest-axis gate. The 20 mm hit criterion is a separate diagnostic. The offset is a shared angular error of 1.26 mrad. Geometry alone passes this biased configuration. A static survey removes most of the bias without changing the visible rays. See [[Clock alignment]] for unsynchronized device clocks and [[Lighthouse]] for how the original study supplies its pose observations.

[Solver](../lab/src/sweeps.py) · [Parameter file](../lab/results/sweeps/settings.json) · [Cases](../lab/results/sweeps/summary.csv) · [Gate](../lab/results/sweeps/decision.csv) · [Phase calibration](../lab/results/sweeps/calibration.json) · [Notebook 14](../lab/notebooks/14-Sweeps.ipynb)
