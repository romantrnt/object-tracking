*Independent reanalysis   /   External optical data   ·   [[Sources]]*

# A moving return and a quiet hold

In two placements of a shared stand, a 2017 headset reported positions **817.35 mm** apart. A concurrent WorldViz system reported **5.41 mm** between the same trials. Both instruments had sub-2 mm within-hold P95 in that session. A release rule that sees only short-term stability could miss a frame change.

![[paired-returns.svg]]

*Fig. E5 · Each left label starts with the figure number in [Niehorster, Li and Lappe, 2017](https://doi.org/10.1177/2041669517708205). Blue circles at left show the pooled 95th percentile of distances to each hold's own mean. Green diamonds show the largest distance between different hold means. At right the two colours distinguish the devices, with each series centred separately. New calculations from [v1.0.0](https://doi.org/10.5281/zenodo.569884), CC BY 4.0.*

## What changed between trials?

The first condition covered an unmoved headset with cloth for 5 s. Recording began 5 s after recovery and spanned 2 s. In the second the headset moved while covered and recovered at rest. Following the source analysis, retain the ten visits to the same location. In the third it left the tracked area, recovered in motion, then returned to the stand. Later tests changed station spacing or the unit. The last two rows come from one acquisition.

| Source | Condition | Returns | Samples per hold | Within P95, mm | Diameter, mm | Max count in 20 mm |
|---|---|---:|---:|---:|---:|---:|
| 8 | Fixed, spacing 7.45 m | 20 | 180 | 1.70 | 109.32 | 16 |
| 9 | Moved, stationary recovery | 10 | 180 | 1.88 | 95.49 | 6 |
| 10 | Moving recovery | 20 | 180 | 0.75 | 1,970.24 | 7 |
| 11c | Moving, spacing 5 m | 20 | 180 | 1.68 | 2,021.22 | 3 |
| 12c | Second system, 5.66 m | 20 | 450 | 1.61 | 817.35 | 7 |
| 13c | Concurrent PPT | 20 | 450 | 0.34 | 6.05 | 20 |

The last column asks how many return means **could** lie within 20 mm of some one point. Repositioning contributes in all but the fixed condition. A common rigid transform cannot change a diameter. The two tracked points have different lever arms, so rotation can change their relative motion. Trials 3 and 5 maximize the mismatch in the paired data. The [190 pairs](../lab/results/vive/paired.csv) share 20 placements. Do not interpret them as 190 independent replications.

The joint files carry one distinct timestamp per 450-frame trial even though coordinates vary. The archived measurements cannot date a first valid sample or establish a 450-frame duration from those timestamps. See [timing check](../lab/results/vive/timing.csv). The paper's separate camera-based motion-to-display test reports about 22 ms as an upper bound. Keep that result distinct from the age of a runtime pose in [[Runtime pose]]. Neither result characterizes a current Lighthouse 2.0 tracker.

## Which trial moved by 153 cm?

![[return-radius.svg]]

*Fig. E6 · Left, full vertical offsets after subtracting the mean of the twenty trial means in Fig. 11c. Right, the smallest ball containing at least the indicated number of returns, computed separately in three datasets. Fixed tip uses [Rijnieks v2.1.0](https://doi.org/10.5281/zenodo.23338806). Fixed headset and PPT use Figs. 8 and 13c. Both archives are CC BY 4.0.*

On [page 16 of the paper](../lab/reading/Vive-2017.md#page-16), the second large excursion is labelled trial 18. With the archive's one-based ordering, trial 18 gives −9.14 cm in Y and −0.46° pitch. Trial 19 gives +152.81 cm and +18.64994°. All five printed values match trial 19 to the displayed precision. The plotted excursion lies between 18 and 20. GNU Octave and Python agree on all 120 centred entries. This is a discrepancy in indexing or labelling. Its origin remains unknown. The [audit](../lab/results/vive/caption-check.json) preserves both. The other four caption checks agree.

## How many could share a reference?

For $n$ trial means define $r_k=\min_c\,d_{(k)}(c)$ where $d_{(k)}$ is the $k$th smallest of their Euclidean distances to $c$. For the best set of $k$ points a smallest enclosing ball has its centre in the convex hull of its contact points. Otherwise the centre could move closer to every contact. In three dimensions at most four affinely independent contacts suffice. For each candidate set with first point $x_0$ and rows $u_i=x_i-x_0$, solve $u_i^T(c-x_0)=\|u_i\|^2/2$ for the minimum-norm offset in their span. Test every point against that centre. The [record of centres and supports](../lab/results/vive/radius.csv) uses millimetres relative to each ensemble mean.

For Fig. 11c, a pairwise check would allow four points with diameter ≤40 mm. The best four require 20.433 mm. For the ten [[Stationary returns]], points 2, 5 and 10 fit a ball of radius 9.071 mm. Even the best four require 28.303 mm. The fixed headset would need 54.662 mm for all 20 returns and 25.863 mm for the best 19. This is the optimistic radius over hypothetical references. It says nothing about where the physical reference actually lies. A recorded offset should trigger an independent room check before [[Release rule|resuming output]].

[[34 Shared stand]] · [21-Reentry](../lab/notebooks/21-Reentry.ipynb) · [Trial means and angles](../lab/results/vive/return-trials.csv) · [Hold statistics](../lab/results/vive/summary.csv) · [Original archive](https://doi.org/10.5281/zenodo.569884) · [Provenance](../lab/results/vive/provenance.json)
