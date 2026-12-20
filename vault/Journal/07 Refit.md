*07  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the receiver estimate the missing velocity?

The ideal intervention in [[06 State test]] requires a reference. The new fit uses only received positions, capture times and the two nominal amplitudes. For each coordinate it minimizes $\sum_i (z_i-b-v(t_i-t_*))^2/a_i^2$. Distinct delivery times define epochs. Packets arriving together both enter the fit. The angular estimate stays untouched.

The [input builder](../lab/src/refit.py) creates the observed positions independently of the error-coordinate solver. The solver subtracts the simulated secant velocity only when converting the fitted value to the internal error representation. A later replay retains the same fitted estimate at the intervention time. No future measurements enter that fit. Each base and modified trajectory matches through the release sample.

| Gap | Epoch | Wait at most | Base failures | Fit failures | Worst fitted tip |
|---:|---:|---:|---:|---:|---:|
| 2.5 s | 3 | 28 ms | 54 | 0 | 17.10 mm |
| 2.5 s | 6 | 40 ms | 54 | 6 | 23.20 mm |
| 2.5 s | 10 | 62 ms | 39 | 8 | 24.81 mm |
| 3.0 s | 3 | 28 ms | 64 | 20 | 23.54 mm |
| 3.0 s | 6 | 40 ms | 64 | 64 | 37.87 mm |
| 3.0 s | 10 | 60 ms | 64 | 64 | 40.84 mm |

**Decision.** Retain this as a candidate for further tests. Later epochs give a better velocity slope in some cells but leave the already accumulated position error in place. Even the successful 2.5 s third-epoch cell has a worst wall deviation of 47.25 mm. The comparison uses the same 64 starts to diagnose the earlier failures. It is exploratory.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/refit.py
```

[Change](../lab/history/development/07-refit.patch) · [Run log](../lab/history/development/07-refit.log) · [Before masking](../lab/results/timing/optical_before_mask.csv) · [All 384 pairs](../lab/results/timing/slope_trials.csv) · [Summary](../lab/results/timing/slope_summary.csv)

The refit uses the delivery order in [[Packet clocks]] and preserves earlier outputs from [[Fixed gain replay]].

**Next.** Rebuild the independent 15-state error filter. Its motion, velocity uncertainty and observation units differ from this demonstration.
