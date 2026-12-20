*Research   /   Measured radio   /   [[Wireless sensing]]*

# Where is the scatterer?

**A four-array Wi-Fi system can recover a useful planar trajectory here. Its 95th-percentile error is 775 mm.** This is a measured, room-referenced point on a person. The receiver arrays share a clock and phase reference. The person carries an optical prism for scoring. Nobody in the dataset carries a tracked brush. No optical blackout or wall hit is labeled.

![[passive-peak.svg]]

*Fig. 1.* A. One solution per group, scored twice. The curves stop at 1.48 m for legibility, with all 556 groups in both denominators. Dots are P95. B. Group 264 (zero-based). Darker blue means larger angular likelihood. White squares are array centres, the blue circle is the mean reference and the diamond is the fitted solution. The other end of the room looks plausible. Estimates, overlay and statistics computed here from [Euchner et al., ESPARGOS-0007 V1](https://doi.org/10.18419/DARUS-4973), CC BY 4.0.

## What the experiment measures

Four unsynchronized ceiling transmitters illuminate the area. Four synchronized panels receive 802.11n at 2.472 GHz. Each has two rows of four elements spaced by 60 mm. Per packet we get 53 complex coefficients for each of 32 elements plus RSSI. The target changes the scattered field. This differs from a UWB tag reporting distance or a timestamped bearing from [[IR cameras]]. Only a single target is intended to move in this experiment.

The dataset's generic `format.pos` calls the prism a transmitter reference. The [variant descriptions](../lab/DATA.md#array), [acquisition guide](https://espargos.net/datasets/data/espargos-0007/) and paper identify **a passive target**. Each of the four fixed transmitter IDs appears along the route. For the person the prism is on a helmet, for the robot on its reflecting load, and the empty file has no position. Keep the published right-handed metre frame, including its negative vertical coordinates. No rigid registration to the 10 m room is available.

## Table I, triangulation, human

The 33,011-packet random walk spans 560.002 s. Start a group at the first remaining packet, include the following second, require every source and retain the last partial group when complete. The partition covers every packet. No test XY labels reach the solver. Two inputs **do** use the full record. The projector learns the dominant field from that file. The published implementation takes the mean reference height, here −0.50978 m, to instantiate the known-height model. Report both conditions when comparing online methods.

| Statistic, planar m | Published | Independent, group mean | Independent, last packet |
|---|---:|---:|---:|
| Mean distance | 0.322 | 0.32213 | 0.37575 |
| RMS distance | 0.499 | 0.49886 | 0.53235 |
| Median | 0.227 | 0.22715 | 0.30170 |
| P95 | 0.775 | 0.77479 | 0.82242 |
| Maximum | — | 5.99949 | 5.94714 |
| Within 20 mm | — | 4/556 | 3/556 |

The median distance between reference positions at these two instants is **208 mm** using the group's mean coordinate and the last packet. The median last timestamp is **492 ms** after mean capture. This excludes computation and rendering. Holding height fixed at −0.50 m gives 0.77547 m at P95 on group means. Changing assumed height by a quarter metre in each direction gives 0.720 and 0.815 m. Choosing the best plane on this test would use the answers.

## How to reproduce the bearings

Scale each complex channel by $10^{r/20}$ for its RSSI $r$. Within transmitter $s$, arrange the 1,696 coefficients as one row $x$. If $V_s$ contains the two leading right singular vectors of those rows, retain

$$
y=x-(xV_s)V_s^* .
$$

The dominant mode alone explains 95.7–97.4% of that file's energy depending on transmitter. Form the $4\times4$ covariance across columns for each panel by accumulating both rows and all tones, averaging within transmitter and summing across transmitters. Use forward–backward averaging, a rank-one signal subspace and the root closest to the unit circle from inside the noise polynomial. Its phase gives $\alpha=\arcsin(\arg z/\pi)$, its radius the heuristic weight $\kappa=5|z|^6$. A positive synthetic phase ramp checks the sign.

For candidate $p$ on the assumed plane and panel centre $a_i$, project $p-a_i$ onto the panel forward and right axes. The resulting angle is $\theta_i(p)$. Maximize $\sum_i \kappa_i \cos(\theta_i(p)-\alpha_i)$ from a common 100 × 100 grid, then refine continuously with an analytic gradient. The implementation uses a different eigensolver and objective parameterization from the authors. It agrees to all four reported decimal precisions. Neither the root radius nor the objective is a calibrated error probability.

## Why the largest miss matters

Between 266.345 and 267.345 s the mean prism coordinate was (3.605, 3.504) m. The solution was (−2.394, 3.612) m. For the west panel the measured angle was −74.34°, versus −3.84° at the prism. Its weight was 0.894. The north and south weights together were just 0.127. The estimate lands within 1 mm of the point where the west panel's forward and right projections both vanish. Azimuth is ill-conditioned there. The precise limiting angle varies with rounding. Removing the west panel leaves **850 mm** of error. This is a geometric diagnosis, not proof of a particular reflection path.

Rank the 556 groups by the maximum shift when one panel is dropped on the grid. The worst miss ranks first. Keeping 529 groups lowers P95 to 0.731 m, but the worst retained miss is still 2.743 m. These are retrospective coverage points, with no deployment threshold fitted. Compare [[Path order]] for an independent timing pitfall and [[Blackout indicator]] before attaching a coarse location to a precision interaction.

[Packets](../lab/results/passive/walk-packets.csv) · [Groups and recovered roots](../lab/results/passive/paper-track.csv) · [All height and spacing controls](../lab/results/passive/paper-scores.csv) · [Worst group](../lab/results/passive/extreme.csv) · [Drop-one ranking](../lab/results/passive/jackknife.csv) · [Public and independent definitions](../lab/results/passive/paper.json) · [[59 The passive point]]

For a separately fitted projector, exact output times, shorter windows and a stationary control see [[Passive deadlines]].

Recalculate in [33-Prism](../lab/notebooks/33-Prism.ipynb). See [[Instrument gallery|the running application]].
