# Where does an additional view help?

[Interactive study](https://romantrnt.github.io/object-tracking/?lang=en#survey) · [Calculation](survey.py) · [Data](survey.json) · [Visibility code](../src/room.rs)

A node is a convenient location to compare sensors. The reference layout puts four high and four low near the corners, then adds a ceiling view at the centre. This study asks which gains survive when each estimate uses exactly **four** camera observations. It also examines a different question for radio. Can a set of ranges constrain height?

## Two experiments on the same point

The static target is one identified point. All optical centres, anchor coordinates and times are known exactly. Each selected camera contributes a direction. A separate range experiment puts an anchor at each corresponding location. There are no Lighthouse sweeps, IMU, orientation states or pose updates in this calculation.

For a target $p$ and a sensor at $a_i$, let $d_i = \|p-a_i\|$ and $u_i = (p-a_i)/d_i$. All coordinates are in metres. The Jacobian of the unit direction is $(I-u_i u_i^T)/d_i$. Bearing errors are independent, zero mean and locally Gaussian with a standard deviation of 1 mrad in each of two orthogonal directions perpendicular to $u_i$. Summing their local information gives

$$
J_{\rm cam} = \sum_{i\,\mathrm{clear}} \frac{I-u_i u_i^T}{\sigma_\theta^2 d_i^2}.
$$

With radians and metres this expression gives inverse square metres. The implementation uses milliradians and metres to obtain inverse square millimetres. A direction constrains displacement across its ray. Large distance weakens that constraint. Nearly parallel rays provide little information along their shared axis.

A range measurement has Jacobian $u_i^T$. For independent unbiased ranges of equal standard deviation $\sigma_r$ and no unknown common clock offset,

$$
J_{\rm range} = \frac{1}{\sigma_r^2}\sum_i u_i u_i^T,\qquad
\mathrm{PDOP} = \sqrt{\mathrm{tr}\left[\left(\sum_i u_i u_i^T\right)^{-1}\right]}.
$$

The dimensionless position dilution of precision (PDOP) multiplies the one-range standard deviation to give the local 3D RMS lower bound. At the illustrative scale of 80 mm, a PDOP of 1.81 corresponds to about 145 mm. Both noise levels are assumptions for sensitivity analysis. The screen blocks light only. The radio calculation deliberately excludes body shadowing, excess path length and multipath.

For either observation model a locally unbiased estimator has covariance bounded below by the inverse Fisher information matrix under the usual regularity assumptions. The scalar quantity reported here is $\sqrt{\mathrm{tr}(J^{-1})}$. A smaller value means a more favourable local geometry. The actual error may be larger. A local bound also misses global ambiguity, such as mirror solutions for ranges to coplanar anchors. A small bound cannot certify a maximum error or even guarantee that a unique solution exists.

## Sampling the room

The 10 × 10 × 3 m room contains 40 × 40 × 12 equal cubes of side 0.25 m. Each of the 19,200 cell centres has equal weight. In the optical screen trial, a closed box occupies X = 2–8 m, Y = 3.365–3.435 m and Z = 0–2.4 m. Excluding its 240 interior centres leaves 18,960 points. A slab intersection test rejects a ray crossing the box. The separate display slices at heights 0.65, 1.50 and 2.50 m use the same XY grid. They are additional samples outside the volume summary.

All sensors have unrestricted viewing angle and range. The target emits in every direction. A cell very close to a camera can therefore look unusually favourable. Position errors of the nodes, optical calibration uncertainty, clock errors, marker identification and correlated errors can all change these results.

The table contains the **spatial 95th percentile of the local bound** for each case. Each column has its own sampling rule. The first four result columns are in millimetres. The last column is dimensionless. These values describe geometry across a grid. They are neither observed error percentiles nor confidence intervals over repeated trials.

| Camera or anchor locations | Open | Screen | Normalized screen | Best four on common cells | Range PDOP |
|---|---:|---:|---:|---:|---:|
| N1–4, upper corners | 8.26 | 11.67 | 8.69 | 8.62 | 23.28 |
| N1–4 and N9, ceiling centre | 5.92 | 9.12 | 6.94 | 6.63 | 20.06 |
| N1–8, both corner levels | 5.46 | 7.95 | 8.17 | 7.24 | 2.09 |
| N1–9, all locations | 4.41 | 6.35 | 6.55 | 5.39 | 1.81 |
| N1–8 and shifted ceiling view | 4.64 | 6.29 | 7.48 | 6.06 | 1.87 |

## Separating count from geometry

**All available views.** Each clear camera contributes once. Extra independent observations add positive semidefinite information, so improvement with nested layouts is built into this local model. This comparison alone cannot isolate viewing geometry.

**Normalized information.** For $m$ clear cameras, multiply the sum of their information matrices by $4/m$. This assigns a total weight of four to each cell, shared equally among clear directions. For $m<4$ it amounts to collecting more information per available view. It is an idealized sensitivity comparison. The ordering changes. Five locations now outperform eight at the spatial 95th percentile.

**Exactly four cameras.** Restrict every layout to the same 6,442 exterior points where N1–4 all have a clear path. At each point enumerate every subset of four distinct visible cameras and take the smallest bound. With nine available locations there are at most 126 subsets. The 95th percentile drops from 8.6158 to 5.3920 mm, a 37.4% reduction while retaining exactly four bearings. This exposes the value of having a choice of directions. Selection uses the true position, so it is an oracle comparison. A practical selector would use an uncertain predicted position. The test excludes many highly occluded points and establishes no benefit for those points. It also keeps measurement count fixed while allowing different numbers of installed cameras.

**Nearly coplanar radio anchors.** With only the four upper corners, the vertical derivative of every range vanishes at Z = 2.75 m. Along this plane the range Jacobian loses rank. The volume lattice misses that exact plane. Adding N9 just 0.15 m above the upper anchors provides limited vertical diversity over much of the room. Moving four anchors to a second level changes the range PDOP distribution substantially.

## Sensitivity to moving one camera

Keep the corner nodes fixed. Test 25 ceiling positions with X and Y drawn from {1, 3, 5, 7, 9} m at Z = 2.90 m. Rank by fewest singular exterior cells, then lowest screen P95 rounded to four decimals and finally lexicographic XY. The best candidate at (5, 3, 2.9) m lowers the original screen score from 6.3506 to 6.2943 mm. With a held-out screen mirrored to Y = 6.6 m the shifted score rises to 6.8394 mm. The centre remains at 6.3506 mm by symmetry. A gain of 0.0563 mm on the selection geometry becomes a loss of 0.4888 mm on the mirrored geometry. The comparison supports keeping a neutral reference location when the obstacle location is uncertain. Only this finite candidate set and two screens were tested.

## Reproduction and checks

Run `node docs/experiment.mjs` after building the WebAssembly module, then `python3 docs/survey.py` with NumPy. [The full reproduction script](reproduce.sh) runs the stages in order.

- The script compares the clear-ray histograms to the WebAssembly results for two and four upper stations on all three slices. It checks rank deficiency for one bearing and for coplanar ranges, and verifies monotonic bounds for nested observation sets.
- The inverse is undefined when the least eigenvalue is at most $10^{-10}$ times the largest. Such cells are counted separately as invalid and excluded from finite quantiles. The reported volume grids have zero singular exterior cells. Summary values use full precision before rounding to four decimals.
- Each map is a flat array with X increasing rightwards and Y decreasing downwards. Values encode tenths of a millimetre for bearings and hundredths of a PDOP unit for ranges. The codes −1 and −2 denote excluded material and deficient rank. Each search result has fields X, Y and screen P95 in mm.

## Further reading

[Sensor Networks for Optimal Target Localization with Bearings-Only Measurements in Constrained Three-Dimensional Scenarios](https://pmc.ncbi.nlm.nih.gov/articles/PMC3812610/) discusses information criteria for angular localization. The local tangent-plane noise convention above is explicit so that angular coordinate conventions can be distinguished. [Cramér–Rao-Type Bounds for Localization](https://doi.org/10.1155/ASP/2006/94287) treats noisy range measurements. All room dimensions, candidate layouts and numerical results on this page belong to this calculation.
