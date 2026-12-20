*Decisions    /    Missing observations    /    Synthetic counterfactual*

# A perfect blackout signal can miss every error

[[Device-free motion]] carries no synchronized optical-loss labels. Give the receiver a stronger, idealized bit instead. It turns on at the exact moment both optical paths close and off when they reopen. This experiment **only suppresses output**. It introduces no correction, tracker hardware or recorded Wi-Fi input.

![[recovery-cue.svg]]

*Figure 1. Synthetic biased ranges with optical age and covariance checks. Left, 32 paired draws, original timing. A sample can appear in more than one bar. Right, count each emission at most once. Within each row the two policies emit exactly the same number of poses per draw. In the short case the two symbols nearly coincide.*

## Start with the existing consumer

The [[Square root ESKF]] publishes one state every 10 ms. IR poses are captured every 20 ms, Lighthouse every 40 ms and radio snapshots every 100 ms during the shared gap. Nominal transport is 10, 20 and 50 ms respectively. In the biased case two of nine ranges are increased by 450 mm. The [[OSC receiver]] checks the age of the most recent delivered optical capture and the estimated tip RMS. Apply these two checks to **all** requests here. Set the trigger down with no delivery faults. Startup through 50 ms is tabulated separately.

Score centre and physical tip at 20 mm each. Also score the forecast on a wall 30 ms in the future against a proposed 50 mm criterion. Crossing any one threshold counts once in the union. These are separate diagnostic decisions. A predicted RMS of 20 mm is no bound on an individual error.

| Original 2 s loss, unfiltered range bias | Published / 13,280 | Wrong among published | Correct per requested |
| --- | ---: | ---: | ---: |
| First optics received and RMS ≤20 mm | 10,464 | 2,007 | 63.68% |
| Same plus ideal blackout veto | 6,848 | 88 | 50.90% |
| Also require fresh optics ≤80 ms, no veto | 7,072 | 88 | 52.59% |
| Fresh and ideal veto | 6,848 | 88 | 50.90% |
| Fresh, wait 70 ms at return | 6,848 | 1 | 51.56% |
| Fresh, wait 90 ms at return | 6,784 | 0 | 51.08% |
| Fresh, gate biased ranges at the filter | 7,072 | 0 | 53.25% |

Every row uses 415 requested instants per draw and 32 draws from seed 6319. With no freshness check the ideal bit catches 1,919 problem samples at a cost of 1,697 good samples. With the check active, the 224 outputs suppressed by the bit are **all good**. All 88 errors occur after reopening. Thirty of the first 32 return samples fail at least one test. [[Release rule]] finds a related transient in a separate fixed-gain estimator.

## Equal coverage and generalization

A retrospective diagnostic counts how many stale-but-allowed samples the perfect veto would suppress in each draw, then withholds the same number of eligible samples after return. The fixed holds are implementable. They start on the first fresh receipt after an age violation, without knowing the true end of the obstruction.

| Stress test | Equal count sent | Errors, veto | Errors, equal return hold | Fixed 90 ms, errors / sent | Range gate alone, errors / sent |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original 2 s | 6,848 | 88 | 1 | 0 / 6,784 | 0 / 7,072 |
| Short 0.75 s | 10,848 | 2 | 0 | 0 / 10,816 | 0 / 11,104 |
| Late 2 s | 6,720 | 94 | 0 | 0 / 6,688 | 0 / 6,976 |
| Fast 2.5 s | 5,088 | 349 | 96 | 76 / 5,056 | 2 / 5,344 |
| Slow 3 s | 3,584 | 227 | 50 | 43 / 3,520 | 0 / 3,808 |

The last three profiles add 0–40 ms jitter. Fast and slow use 1.6× and 0.72× route rates. These change several conditions at once, so differences between rows cannot be assigned to speed alone. Trials share one motion and one packet schedule within each row. The delayed release costs time. A 90 ms hold first publishes at +100 to +140 ms. Its remaining slow-case tip errors occur as late as 440 ms after reopening.

**Decision**  Keep age and innovation tests, track wall prediction separately and investigate re-entry. A perfect interval is useful against an uncertainty-only baseline but offers no gain as a synchronous veto over the existing age rule here. It cannot restore XYZ, tip or direction. This is no upper bound on every possible predictive cue. A warning of impending corruption or independent knowledge of residual errors could have different value. [[Correlated faults]] explains why the range gate can also fail.

**Needed evidence**  For a real increment, label optical validity, object identity, fabric motion, fan-only and still-occupied periods separately under consent. Record the RF channel, common timestamps, optical packet receipts and independent tool and wall truth. Freeze a causal cue on development sessions. Compare against the strongest no-cue check, equal-coverage withholding and circularly shifted cues on held sites and people. Report false vetoes per minute, coverage, errors per request and recovery after reopening. No private sensing is required for this study.

[[54 A perfect indicator]] · [Replayed emissions](../lab/results/wifi/cue.npz) · [Exact totals](../lab/results/wifi/cue-totals.csv) · [Other trajectories](../lab/results/wifi/return-cue.csv)

Recalculate in [31-Cue](../lab/notebooks/31-Cue.ipynb). See [[Instrument gallery|the running application]].

[[Five consecutive outputs]] tests whether a short interval of apparent recovery persists. Errors can return even after the fifth pass.
