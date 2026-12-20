*Radio geometry  /  100 ms   ·   [[Signed radio data]]   ·   [[37 Signed differences]]*

# Can a complete ring certify a position?

No. For synchronous measurements let $D_i=d_i+b_i$ be any eight apparent ranges, including different path delays. The loop sum cancels exactly.

$$\sum_{i=0}^7(D_{(i+1)\bmod 8}-D_i)=0.$$

Even a different position $s'$ can satisfy the same cycle constraint. Choose $b_i=\|s'-a_i\|-\|s-a_i\|+c$ with $c$ large enough to make all delays nonnegative. Then every difference is consistent with $s'$. Asynchronous packets add a second issue since the target moves between edges. Closure can diagnose some timing or link faults. It supplies no bound on position.

![[difference-cycle.svg]]

*Left. Single-start robust fit. Threshold learned on one clear flight and evaluated on 20 other mode 2 flights. Right. Two starts with a volume check, all available flights and modes. Bars are nested within the original requested slots. [Threshold table](../lab/results/tdoa/refined-closure.csv) · [Two starts](../lab/results/tdoa/dual-summary.csv).*

## Use only packets available at the end

For each complete 100 ms slot solve for end position $p$ and velocity $v$ using $s(t_i)=p+(t_i-t_{end})v$. Apply Cauchy loss to each difference with 0.20 m scale and a 1.2 m/s Gaussian velocity prior. Reset the initial guess every slot. Require six packets, position geometry with minimum eigenvalue above $10^{-4}$, finite states and a small final step. Fit time is outside the timing budget here. Vicon enters only the score.

The gate requires all eight medians in the slot and an absolute sum below 107.91 mm, the 90th percentile on `const4-trial1-tdoa2-traj1`. The following results exclude that flight. [Implementation](../lab/src/tdoa_refine.py) · [Reference fits](../lab/results/tdoa/refined-direct.csv).

| Condition | Requested | Released | Scored | ≤20 mm | >100 mm | P95 (mm) |
|---|---:|---:|---:|---:|---:|---:|
| Fit | 25,462 | 25,426 | 25,257 | 30 | 22,643 | 796.44 |
| All eight | 25,462 | 23,400 | 23,259 | 29 | 20,730 | 815.61 |
| Closure | 25,462 | 19,128 | 19,020 | 26 | 16,872 | 859.09 |

The gate removes 6,298 outputs. The median error of those retained falls from 244 to 230 mm while the upper tail grows. Selection changes the population while every individual estimate stays fixed.

## A solution above the ceiling

In [these 21 packets](../lab/DATA.md#util) at 99.8 s, a single fit converged to $z=16.71$ m. [Ten starts](../lab/results/tdoa/extreme-solutions.csv) found several local solutions. Add a post hoc boundary using the survey box padded 0.5 m and compare two paths from the same centre, direct robust fitting and three plain updates before robust fitting. Prefer the admissible lower cost. This drops the 15.44 m miss to **235 mm** in that slot. In paired scores 283 alternatives improve by over 20 mm and 47 worsen by over 20 mm.

Across both modes 49,554 slots yield 49,428 outputs. Of 49,069 with reference, **55** are within 20 mm and **43,803** exceed 100 mm. P95 is **672.45 mm** and the maximum is **2,856.51 mm**. A 100 mm agreement check retains 48,290 outputs with a 2,839.93 mm peak. Agreement can coexist with a common error. [All slots](../lab/DATA.md#util) · [Volume check](../lab/results/tdoa/room-guard.csv).

These are tag-only short fits to external data. The fitted choices are exploratory, the room and the motion differ from [[Study design]], and the estimator uses neither inertial history nor a previous state. See [[Correlated faults]] for the separate simulated recursive filter.
