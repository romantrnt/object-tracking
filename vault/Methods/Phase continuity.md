*Radio   /   Phase continuity   ·   [[49 A missing cycle]]*

# A prediction can be counted twice

In a pair of cabled antennas, one packet supplies two peaks in the same channel response. Their phase difference removes a common phase offset. A new packet measures a change in the **difference of path lengths** modulo a wavelength. At 3.993 GHz the wavelength is 75.08 mm. This is a distance-difference experiment. It does not directly measure the tip or the beam.

## The first returning peak

Let $u_k$ be the last accepted cumulative phase, $z_k$ its wrapped observation and $t$ the first return. With three missing packets and a constant phase increment of 0.24 rad, a running prediction advances by $3\times0.24$ rad. The returned phase $z_t-z_k$ spans **four** steps. Adding those four steps to the prediction advances seven steps. The excess represents **8.60 mm** of path difference. Requiring one update per interval fixes this example.

The [released implementation](https://github.com/yifeng361/UTrack3D/blob/d3e36b5bcde310cb2da8e06e4f2facb90016f7ee/utils/Tracker.py#L335-L410) holds the previous measured phase while advancing the accumulated phase. Its next measurement adds an increment from the last measured peak. Over 80 observed returns on individual boards in [[Path order]], 79 give a local discrepancy exceeding 0.1 mm modulo one wavelength. The cause of a missing phase may be a missing packet or a peak for which the decoder found no usable pair.

A phase-consistent re-entry is

$$u_t=u_k+\mathrm{wrap}(z_t-z_k)+2\pi n.$$

The shortest arc sets $n=0$. Another option selects the integer nearest a forecast of $u_t$ based on the latest step or a line through five consecutive observations. All three choices can agree modulo $2\pi$ while disagreeing about distance.

![[phase-return.svg]]

*Fig. E8 · Artificial omissions on recorded phase sequences. Left, the fraction of windows whose worst receiver differs by over half a wavelength from its own uninterrupted solution. Right, the fraction of first returns for which every board admits one candidate. The overlapping windows are descriptive and carry no binomial interval. Source [Cao and Dhekne, 2024](https://doi.org/10.5281/zenodo.11496545) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Peak choices remain fixed. The loss and controls are synthetic.*

## A velocity constraint has a cost

Under a direct-path model each distance can change by at most $v\Delta t$. For a differenced path $d$ and a declared error allowance $e$, retain each integer $n$ satisfying

$$|\Delta d_\mathrm{wrapped}+n\lambda|\le 2v\Delta t + e.$$

For $v=0.65$ m/s and $e=4$ mm, one missing slot gives one candidate on all boards in 4,046 windows. One disagrees with uninterrupted processing because the observed change exceeded the assumed envelope. With two missing slots the rule admits 3,936 of 4,029. With three it admits 764 of 4,012. With four it admits **none of 3,995**. Waiting for the next packet may increase the ambiguity further. The 4 mm allowance is illustrative. Use an independent absolute observation to re-initialize when the cycle count is unknown.

## Does the fix improve position?

Keep peak choices and the nonlinear solver identical. Use the natural gaps. For each policy estimate a fresh registration on the first 40% of the same crop, apply the 1.25 s guard, then test on the same later points. Enforce a separate 1.5 × 0.8 × 0.8 m desk envelope in the receiver frame. This is a proposed release check.

| Test | Released P90 | Shortest arc P90 | Five-point forecast P90 | Covered by forecast |
|---|---:|---:|---:|---:|
| 1 | 54.77 mm | 55.48 mm | 69.61 mm | 267 / 267 |
| 2 | 21.62 mm | 13.36 mm | 13.36 mm | 902 / 902 |
| 3 | 21.64 mm | 39.18 mm | Withhold | 0 / 587 |

The projected solution on test 3 left the table. Extrapolation selected multiple windings over closely spaced failures early in the recording. With fewer than five valid packets, the five-point rule falls back to the last step. The solver constrains motion by ±0.2 m per coordinate per update. That box can move, so it cannot enforce a fixed workspace. The [unrestricted diagnostics](../lab/results/channel/phase-scores.csv) retain even the divergent result. Sharing the original test 2 registration instead of refitting changes the shortest-arc P90 from **13.36 to 135.62 mm**. A new fit can absorb a persistent displacement.

**Decision.** Retain the existing room estimator. Record phase quality, missing observations, cycle ambiguity and a separate workspace check before admitting any such channel. Keep [[UWB]] ranges, [[Signed radio data]] and differential phase as separate observables.

[Returns by receiver](../lab/results/channel/observed-gaps.csv) · [All erased windows](../lab/results/channel/erasures.csv) · [Admission table](../lab/results/channel/branch-counts.csv) · [Desk check](../lab/results/channel/desk.csv) · [Trajectory comparison](../lab/results/channel/phase-frames.csv) · [Notebook](../lab/notebooks/28-Phase.ipynb)

[[63 Two inputs at the threshold]] isolates two windows where the archived and re-extracted phases straddle the acceptance boundary.

## When a unique cycle is wrong

For stored example 2 set the assumed maximum speed to 0.10 m/s. With 12 hidden packets, 4 mm allowance and 167.52 ms median separation, all 1,783 tested windows have a unique candidate on every board. In **266 windows** at least one board disagrees by more than half a wavelength with uninterrupted processing. The slow bound discarded the matching cycle. Here the bound is deliberately wrong. Passing an integer test proves consistency only under its assumptions. [Inputs](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/phase.csv) · [84 cases](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/winding.csv) · [[65 False certainty]].

[Enumerate the candidate cycles](../lab/notebooks/37-Winding.ipynb) and compare the first disagreement in [[68 One sample later]].
