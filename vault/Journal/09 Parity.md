*09  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Are the individual trajectories consistent?

I paired every condition by its noise draw, rebuilt only from the earliest changed measurement, and froze the published states. At ticks 155, 351 and 420 a separate full recomputation verified the clean-range history. The square-root factor from [[08 QR filter]] never reads the source filter.

| Two-second gap | Synchronous peak | Delayed peak |
|---|---:|---:|
| IMU | 59.27 mm | 53.11 mm |
| Clean ranges | 35.16 mm | 31.00 mm |
| Biased N1 and N5 | 314.02 mm | 332.97 mm |
| Same bias, 3σ gate | 39.48 mm | 35.35 mm |

**Verification.** Twelve synchronous cases and eight delayed cases each use 32 draws. All 384 synchronous peaks match the four-decimal tables to under 0.000051 mm. All 1,280 delayed per-draw maxima match within $1.5\times10^{-10}$ in the respective units. The 60,480 exported first-draw fields agree to the stored seven-decimal precision. Motion differs between columns, so interpret each column separately.

**Conditional result.** Clean delayed radio wins 28/32 paired comparisons with inertial coasting. The median paired difference is −22.38 mm (percentile bootstrap 95% interval −30.37 to −11.27, 20,000 resamples, seed 42). Only one radio run clears the sampled limit throughout the gap. The forecast helps every clean run but hurts all 32 biased runs.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/navigation.py
```

[Change](../lab/history/development/09-navigation.patch) · [Run log](../lab/history/development/09-navigation.log) · [Synchronous parity](../lab/results/sync/against_source.csv) · [Delayed parity](../lab/results/chain/against_source.csv) · [Per draw](../lab/results/chain/draws.csv) · [Pairing](../lab/results/chain/paired.csv) · [First-draw packets](../lab/results/chain/ranges-packets.csv) · [Innovations](../lab/results/chain/gate-innovations.csv)

Compare within a column using [[Synchronous gap]] or [[Delayed fusion]]. Their trajectories differ. [[Square root ESKF]] supplies the common inference step.

**Next.** The published receipt-time control moves all delayed packets, including optical ones before the gap. Separate the channels and test weaker NLOS offsets with new draws.
