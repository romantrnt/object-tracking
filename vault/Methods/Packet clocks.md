*Timing   /   Information available at a deadline*

# Three instants for one observation

A sensor captures at $t_c$. The host receives the packet at $t_a$. The display exposes a spot at $t_l$. A packet can contribute to the state emitted at $t_k$ only if $t_a\le t_k$. Its measurement equation belongs to $t_c$.

![[packet-clocks.svg]]

*Fig. T1 · Open circles mark capture. Filled circles mark delivery. Short lines show transport. The vertical rules delimit the 1.50–3.50 s optical capture gap. A green Lighthouse packet still arrives exactly at its start. The 1.50 s range burst arrives at 1.55 s.*

| Stream | Step in the browser | Step in delayed fusion | Delayed fusion lag |
|---|---:|---:|---:|
| [[IMU]] | 2 ms | 10 ms | 0 ms |
| [[IR cameras]] | 8 ms | 20 ms | 10 ms |
| [[Lighthouse]] | 10 ms | 40 ms | 20 ms |
| [[UWB]] | 50 ms | 100 ms | 50 ms |

## The operation under test

Keep the set of observations that have actually arrived. At a new emission find the earliest capture touched by a newly arrived packet. Restore the state just before it, integrate through that interval, insert all known measurements in stable channel order, then publish a new state. Earlier outputs remain unchanged. Count a range rejection only when the corresponding new packet arrives. Replay can reconsider an older update internally.

The implementation retains the full 4.2 s history for transparency. A bounded buffer needs a retention rule, an explicit oldest usable sample and diagnostics for late arrivals. [[Fixed gain replay]] uses a different ring implementation.

The [audit notebook](../lab/notebooks/04-Late-packets.ipynb) rebuilds the input from sparse files and checks snapshots by replaying the entire known prefix. Inspect the [packet ledger](../lab/results/chain/ranges-packets.csv), where one tick is 10 ms and bits 1, 2 and 4 denote the three external channels. The browser additionally reports IMU bit 8.

**Failure to isolate.** The source arrival-time control applies every delayed measurement at receipt. [[10 Clock test]] changes one stream at a time. The result constrains what can be attributed to radio latency in [[Delayed fusion]].

[[Clock alignment]] tests how to recover the common time base from raw ticks.

[[MCAP files]] keeps source publication and host recording times separately for replay.

An OpenXR location request uses a target time. See [[Runtime pose]] for the distinction between that time and an optical capture.

In [[71 One range burst]], a packet captured at 2.50 s reaches the estimator at 2.70 s. Retaining too little history loses the observation. A longer history also admits correlated bias. See [[Correlated faults]].

For a measured service trace and the effects of queueing, see [[Replay cost]]. For packet ownership across a restart, see [[Device identity]].
