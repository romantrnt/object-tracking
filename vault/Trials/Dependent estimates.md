*Information   /   Synthetic stress test   ·   [[31 Pose reports]]*

# Can reporting faster add certainty?

One initial 3D estimate and 60 subsequent position reports describe **one static point**. All components have 8 mm marginal standard deviation. In the shared-error test, the arithmetic mean has the variance of just **1.42** independent estimates. Its RMSE is 11.68 mm. Treating it as 61 independent estimates puts truth inside the nominal 95% region only **1.98%** of the time.

![[dependent-poses.svg]]

*Fig. D1 · Left, the reciprocal variance of the flat mean in units of one marginal variance. Extra correlated reports can dilute the independent first estimate. Right, empirical coverage after 60 reports, 8,192 independent synthetic trials per case. “Shared” includes serial dependence. The offset affects all reports after the initial estimate.*

## One model with a calculable answer

Let $c,u_0,\epsilon_j$ be independent unit normal 3-vectors. Let $u_1=\epsilon_1$ and $u_j=\rho u_{j-1}+\sqrt{1-\rho^2}\epsilon_j$ thereafter. Errors are $e_j=8(\sqrt f c+\sqrt{1-f}u_j)$ mm. For $k$ extra reports the mean has per-axis variance

$$
64\left[f+(1-f)\frac{1+k+2\sum_{h=1}^{k-1}(k-h)\rho^h}{(k+1)^2}\right]\ {\rm mm}^2.
$$

Use $\rho=0.9,\ f=0.6$ in the shared case. The controls separately remove the shared component, then both dependencies, or make every estimate identical. The chosen values test sensitivity. The real serial dependence in [[Stationary returns]] cannot identify these parameters.

| Static shared case | RMSE, mm | Mean NEES, 3 dof | Within 95% region |
|---|---:|---:|---:|
| Keep first | 13.88 | 3.01 | 94.79% |
| Average as independent | 11.68 | 130.11 | 1.98% |
| Equal-weight covariance intersection | 11.68 | 2.13 | 98.89% |
| Known joint covariance | 11.46 | 3.03 | 94.67% |

Ordinary covariance intersection (CI) uses $P^{-1}=\sum_i w_iP_i^{-1}$ with nonnegative weights summing to one. The equal-covariance, equal-weight case retains one marginal covariance. Known cross-correlation permits a generalized least-squares solution. Identical copies reduce to one estimate. The latter solution requires knowledge unavailable from the [[Runtime pose]] alone.

At the endpoint, one statistic per independent trial gives a two-sided 95% mean NEES interval **2.947–3.053** for a correctly specified Gaussian covariance. A conservative bound can produce smaller values. These are pointwise tests, with shared draws across methods. They are distinct from 20 mm pass rates or time coverage.

## A bias changes the decision

Shift the reports 30 mm in X, preserving the same centred covariance. Only **9.33%** of CI regions now cover truth. The estimate is biased. A covariance argument about unknown dependence cannot correct a coordinate frame. Test the room origin independently before applying [[Release rule]].

[Model and seed](../lab/results/opaque/model.json) · [140 rows](../lab/results/opaque/controls.csv) · [endpoint draws](../lab/results/opaque/errors.npz) · [19-Dependence](../lab/notebooks/19-Dependence.ipynb) · [[Sensor diversity]] · [[Sources]]
