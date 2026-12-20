*Two instruments    /    PG-001 · PC-001 · GH-001*    ·    [[Presentation time]]    ·    [[Radio images]]

# One signal for two tools

**A room event has no device address.** Suppose a perfect observer announces when both optical paths to either tool are blocked. At the instant a pixel would be drawn, the application may stop one instrument, stop the room or ignore this signal. An alarm on motion or occupancy is less specific. The question here is how useful the more specific signal could be for a direct veto.

![[cue-pair.svg]]

*Held-out noise and phase, two tools present, exact room frame. Both panels count device outputs at the scheduled presentation instant. A distinct point on the same trajectory can produce a new failure. The independent sampling unit for intervals is the full paired draw.*

## Where the coverage goes

[[Device identity|Current]] requires a live visit and optical age at most 30 ms at use. Forecast 10 ms to the scheduled display. A wrong output misses any one of the 20 mm centre, 20 mm tip or exploratory 50 mm wall budgets. Leave processor losses to [[Presentation time]]. The flag sees no geometry or error.

| Development policy, mixed loss | Used | Wrong | Correct outputs removed |
|---|---:|---:|---:|
| Current at presentation | 30,528 | 9 | 0 |
| Perfect per-device veto | 30,208 | 9 | 320 |
| Perfect room veto | 26,688 | 9 | 3,840 |
| Uncertainty ranking at room-veto count | 26,688 | 2 | 3,833 |
| 20 ms extra wait | 30,080 | 2 | 441 |
| Tip uncertainty at most 7 mm | 30,016 | 0 | 503 |

*PC-001, 51,136 present device requests. The final pending request is censored. At 4.50–5.60 s only OT-17 loses its optical paths. The global veto costs OT-42 3,520 correct reports and 32 extra breaks across 32 draws.* [Scores per device](../lab/results/PC-001/summary.csv) · [raw per-draw counts](../lab/results/PC-001/detail.csv).

The ranking discards exactly the same number of outputs within each draw and device using the largest tip uncertainties. It requires knowing the quota in advance. This is an offline comparison. Rotating the room flag by each nonzero shift removes a median 15,040 outputs and suppresses a median two errors. The [shifted signals](../lab/results/PC-001/shifts.csv) have very different coverage. A lucky shifted alarm can hide a return error by blocking many unrelated instants.

## A causal alternative

Start a counter only after the existing validity checks pass. Require two more consecutive 10 ms steps after every interruption before enabling paint. Reset on the affected channel only. The separate uncertainty rule tests $\sqrt{\operatorname{tr}(P_{tip})}$ before forecasting. Neither changes the physical pose estimate.

| New paired trials, exact registration | Eligible | After extra wait | Errors before → after | P95 time to first output |
|---|---:|---:|---:|---:|
| Both stay | 61,056 / 102,272 | 60,160 | 21 → 0 | 90 → 110 ms |
| OT-17 leaves twice | 49,152 / 91,776 | 48,000 | 30 → 0 | 110 → 130 ms |

The intervals for errors removed are **10–35** and **17–44** counts respectively, bootstrapping 64 complete sessions 5,000 times, conditional on each schedule. There are 11 and 16 sessions with at least one original error. Reusing a shared seed across schedules precludes treating them as independent replications. Waiting costs 8.96 and 11.52 aggregate device-seconds, including the removed errors. Jointly correct simultaneous output covers 26,496 of 51,136 paired instants in the first case. The larger denominator includes the imposed outages. Zero observed failures among the outputs does not establish continuous availability or a maximum guarantee.

A common registration error invalidates both local rules. See [[Check points]]. No synchronized CSI, cloth measurements or end-to-end hardware latency enter these tests. To revisit the decision, acquire a consented paired recording with distinct ground truth for each optical path, device traffic, unrelated motion and precise display timestamps. A cue would need to improve on the local decision at comparable coverage.

[GH-001 observations](../lab/results/GH-001/both-ideal.npz) · [joint sample counts](../lab/results/GH-001/joint.csv) · [return windows](../lab/results/GH-001/recovery.csv) · [paired uncertainty and bounds](../lab/results/GR-001/summary.csv) · [[85 After the gap|Development record]]
