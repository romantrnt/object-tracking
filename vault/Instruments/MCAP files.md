*Instrument   /   Raw observations*

# A file with two clocks

The [MCAP format](https://mcap.dev/spec) stores a data source publication time, a recording time and an optional sequence number. This laboratory uses simulation-relative integer nanoseconds. The source publishes immediately at capture. The host logs on delivery. Sequence is the **capture tick** on a 10 ms grid. These conventions are stored in metadata.

| Packet file | Messages | Use |
|---|---:|---|
| [chain.mcap](../lab/results/mcap/chain.mcap) | 604 | Reproduce draw zero in [[Delayed fusion]] |
| [rail.mcap](../lab/results/mcap/rail.mcap) | 604 | Reconstruct [[Transfer test]] from pixel-derived poses and IMU |
| [jitter.mcap](../lab/results/mcap/jitter.mcap) | 603 | Test out-of-order arrivals, jitter seed 2477 |

Each capture has a prior, 420 inertial intervals, 109 IR poses, 54 Lighthouse poses (53 under jitter) and 20 nine-range bursts. Payloads are JSON with named fields and embedded schemas. The prior holds an initial centre, velocity and rotation. The file contains no reference trajectory.

## A useful breakpoint

Open [10-MCAP.ipynb](../lab/notebooks/10-MCAP.ipynb) and run the cells. Inspect the first reversed IR pair in the [ledger](../lab/results/mcap/jitter-ledger.csv). The earlier capture was still in transit when the later one arrived. Replaying in publication order would give the estimator information it did not have. The [player](../lab/src/capture.py) checks CRCs, sequence and field constraints, then uses the actual time of receipt for admission.

```sh
cd vault/lab
export OT_RUN=results
. tools/env.sh
python -c 'from capture import play; from common import RUN; result,rows=play(RUN/"mcap/jitter.mcap"); print(len(rows),len(result[0]))'
```

The numerical reader is intentionally scoped to the recorded 420-tick experiment. A live adapter needs the actual sampling grid and a policy for IMU loss. Keep the MCAP for computation and the [Rerun recordings](../lab/results/rerun) for visualization. [[22 Packet replay]] gives the equality test and [[Packet clocks]] the scheduling rule.
