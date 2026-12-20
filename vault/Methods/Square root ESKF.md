*Method   /   Inertial navigation*

# Fifteen small errors around a moving body

The nominal state is $(p,v,R,b_a,b_g)$. Its uncertainty lives in the 15-vector $(\delta p,\delta v,\delta\theta,\delta b_a,\delta b_g)$ with $R_{\rm true}=R\exp([\delta\theta]_\times)$. Keep a lower factor $L$ with $P=LL^T$. This reconstruction propagates and conditions the factor using QR. The [source implementation](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.py) propagates a covariance and uses a Joseph update.

## One 10 ms prediction

Subtract the bias estimates from [[IMU]] observations to get $f,\omega$. Write $A=Rf+g$ and $\Delta=\exp([h\omega]_\times)$. The discrete model is

$$
p^+=p+hv+\tfrac12h^2 A,\quad v^+=v+hA,\quad R^+=R\Delta.
$$

The biases have constant nominal values and random-walk uncertainty. With $[x]_\times y=x\times y$ and the right Jacobian $J_r$, the nontrivial blocks of $F$ are

$$
\begin{aligned}
F_{pv}&=hI,& F_{v\theta}&=-hR[f]_\times,& F_{va}&=-hR,\\
F_{p\theta}&=\tfrac h2F_{v\theta},& F_{pa}&=\tfrac h2F_{va},\\
F_{\theta\theta}&=\Delta^T,& F_{\theta g}&=-hJ_r(h\omega).
\end{aligned}
$$

Here $a,g$ subscripts on $F$ denote the two bias blocks. Assemble the 12 noise columns $D$ with the accelerometer contribution shared between position and velocity. A QR factorization of $[FL\ D]^T$ gives the transpose of the next lower factor. No covariance inverse is needed.

## External updates

The optical innovation is $[p_m-p,\log(R^TR_m)]$. A range residual uses the antenna in [[UWB]]. Linearizing the distance yields

$$
H_i=[u_i^T\quad 0\quad -u_i^T R[\ell]_\times\quad 0\quad 0].
$$

For measurement noise factor $S$, factor the following joint matrix into a lower triangle times an orthogonal matrix.

$$
\begin{bmatrix} S&HL\\0&L\end{bmatrix}=
\begin{bmatrix}B&0\\C&D_c\end{bmatrix}Q.
$$

Solve $Bw=z-h(x)$, then inject $Cw$. $D_c$ is the conditional factor. Retract by right rotation, and premultiply its angle rows by $J_r(\delta\theta)$ to express uncertainty about the new nominal rotation. Whitening gives $\mathrm{NIS}=w^Tw$. The scalar gate rejects values above 9. The soft alternative inflates the assumed standard deviation by $\sqrt{1+\mathrm{NIS}/4}$ before conditioning.

## How can we tell if the uncertainty is honest?

NEES is $\|L^{-1}e\|^2$ using the full tangent error against simulation truth. Under an ideal Gaussian model its expectation here is 15. This diagnostic is computed at the final in-gap tick. Mean scalar NIS should be near one before censoring under calibrated range errors. Repeated innovations and rejected updates require care when interpreting a reference interval.

The tip linearization is $J_P=[I,0,-R[\ell_P]_\times,0,0]$. The reported RMS radius is $\|J_P L\|_F$. It is neither a maximum nor a 95% radius.

[Factor code](../lab/src/sqrt_filter.py) · [Numerical tests](../lab/tests/test_square_root.py) · [Independent reset integral](../lab/notebooks/03-Square-root.ipynb) · [Solà, error-state kinematics](https://arxiv.org/abs/1711.02508)

The method was checked before the comparison in [[08 QR filter]]. Test its calibration in [[Synchronous gap]] and its chronology in [[Delayed fusion]].

[[Correlated faults]] compares joint and marginal innovations, selection effects and coverage under shared positive errors.

[[Stationary drift]] converts the noise assumptions into continuous units and tests them against measured stationary rates.
