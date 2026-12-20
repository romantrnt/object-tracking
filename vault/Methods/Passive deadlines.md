*Methods   /   [[Passive position]]   /   Wi-Fi, fixed frame*

# What can be known at a deadline?

**Changing the window changes the question.** A one-second batch can give a good location over a walk and still be too old for interaction. Rebuild the passive receiver with a fixed, separately acquired calibration. Predict the prism location at an exact scheduled time. Count the slots where estimation fails.

![[passive-deadlines.svg]]

*Fig. 1.* Same 560.002 s measured walk. A. All four windows end at the same 504 instants and contain all four transmitters. B. Each row covers **all** deadlines on its own schedule. For each duration the rows show the single observation, one-second running median and gated filter, from top to bottom. The half-metre boundary makes coarse errors visible. It is not the 20 mm instrument criterion.

| Window | Fixes / scheduled | Mean packet age, P50 / P95 ms | P50 at deadline | P95 at deadline | No fix |
|---|---:|---:|---:|---:|---:|
| 125 ms | 3,989 / 4,480 | 61 / 74 | 315 mm | 2,901 mm | 61.375 s |
| 250 ms | 2,228 / 2,240 | 120 / 137 | 257 mm | 1,475 mm | 3.0 s |
| 500 ms | 1,120 / 1,120 | 245 / 266 | 234 mm | 994 mm | 0 |
| 1,000 ms | 560 / 560 | 496 / 523 | 268 mm | 778 mm | 0 |

These are single full-spectrum estimates from received packets only. For every non-overlapping interval $[t-W,t)$, require at least one packet from each transmitter. No extrapolation over empty windows. Membership uses capture time. Acquisition age is a lower bound before queueing, computation and display. For scoring alone, interpolate the released prism track at $t$ between its bracketing coordinates. The last packet in a one-second interval is a median 5.1 ms old, even though the **mean** observation is 496 ms old.

## Use the whole aperture

Freeze the two clutter directions per transmitter on the [NW–SE meander](../lab/results/passive/nw-packets.csv), 9,257 packets with no labels used. Assume the plane $z=-0.50$ m for all subsequent targets. For array $i$, centre $a_i$, column axis $r_i$ and candidate point $p$, predict the actual phase increment across the 60 mm spacing.

$$
\phi_i=\frac{2\pi f d}{c}\,\frac{r_i^T(p-a_i)}{\|p-a_i\|},\qquad
v_i=[1,e^{j\phi_i},e^{2j\phi_i},e^{3j\phi_i}]^T.
$$

For the same transmitter-balanced four-column covariance $R_i$ as [[Passive position]], maximize the sum of normalized Bartlett powers $v_i^*R_i v_i/(4\,\mathrm{tr}\,R_i)$. Search the XY array bounds padded by 1 m on a 120 mm grid, then refine at 40 and 10 mm. This uses the full angular spectrum and the physical direction cosine. There is no independent estimate of height. A point-source sign and grid check on five noiseless directions has 2.4 mm maximum residual.

![[passive-stationary.svg]]

*Fig. 2.* Same one-second inputs per method, same fixed plane. The single-angle fit uses the root and weighting in the replicated model. Variations include the objective, array-angle convention and search boundary. We cannot assign a gain solely to the choice of beamformer. The standing recording is a demanding control even in the absence of fast motion.

| Separate file | Single angle P95 | Full spectrum P95 | Smaller spectrum error |
|---|---:|---:|---:|
| Circle | 0.998 m | 0.655 m | 63/99 |
| Random walk | 1.610 m | 0.778 m | 372/560 |
| SW–NE meander | 2.144 m | 0.897 m | 189/288 |
| Standing | 3.222 m | 4.331 m | 62/82 |

Resampling paired one-second errors in circular 10 s blocks gives a walk P95 difference of −0.832 m (central 95% bootstrap range −1.102 to −0.505 m, 4,000 draws, seed 12701). For standing, the difference is **+1.110 m** despite winning most seconds. These intervals describe this recording with a fixed fit. They do not sample independent rooms.

**Ablations.** The four-panel walk P95 rises from 0.778 to 6.825 m without clutter rejection. Always predicting the array centroid gives 2.929 m. All six pairs of panels give 3.151–4.322 m. The radio packets and source requirements are held fixed, but each pair uses half the aperture channels and the shared four-panel projector. This tests removal after calibration, not construction cost.

## A short observation and a longer memory

At 250 ms, a causal coordinate median over the last four slots drops P95 from 1.475 to **0.921 m** at identical availability, 2,228 of 2,240. Missing current observations still suppress output. At the one-second setting that median has one sample and equals the single solver.

A separate constant-velocity filter uses $0.35^2 I$ m² position noise, 1 m²/s³ white acceleration intensity per axis and a 9.21 innovation threshold for two dimensions. It withholds rejected slots and restarts after more than a second without an accepted position. Its 250 ms P95 is 0.887 m with 27.5 s withheld. On **the same accepted times**, the single solver has P95 0.985 m. Projecting velocity from mean capture to deadline increases P95 to 0.955 m. These are exploratory synthetic noise settings on measured CSI. No coverage or confidence guarantee follows.

**Decision.** The result supports a coarse within-room location under these assumptions. It cannot determine which optical path is blocked or replace [[Path order|time-aligned]] instrument tracking. A single position in a room does not supply the tool direction.

[Calibration](../lab/results/passive/calibration-nw.json) · [All outputs](../lab/results/passive/poses-nw.csv) · [Comparators](../lab/results/passive/fixed-nw.csv) · [Matched times and bootstrap](../lab/results/passive/matched-nw.csv) · [Sequential decisions](../lab/results/passive/sequential-nw.csv) · [Coverage scores](../lab/results/passive/sequential-scores-nw.csv) · [[60 One clock for four windows]]

The assumption of one target fails explicitly in [[An empty room]]. That control also compares a moving reflector and equally long calibration intervals.
