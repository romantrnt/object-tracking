*Timing    /    RT-001 + RT-002*    ·    [[Packet clocks]]    ·    [[76 How much history fits]]

# A correction has a deadline

An old range must be compared with the state at capture, then all affected increments and updates replayed to the present. The remaining time before the next output is finite. [[71 One range burst]] isolates the effect of changing just one burst.

![[history-cost.svg]]

*Left, simulated tip maxima from 32 noise draws during an imposed optical gap. Right, P99 elapsed time from a scheduled request to completion in a sequential service model. Cost was measured locally on one draw, repeated four times. Elapsed time includes modelled backlog. Purple denotes clean radio on the left and the lost view on the right.*

## From the sensor to the wall

Let the request arrive at $t_k=10k$ ms. With measured Python service time $c_k$, the sequential worker finishes at $f_k=\max(t_k,f_{k-1})+c_k$. Even a missed request consumes time. A candidate must finish by $t_k+10$ ms to reach a scheduled display slot at $t_k+30$ ms. This exercise uses fixed synthetic transport and a **modelled** display. It includes propagation, replay, projection and a release check. It excludes network service, serialization, graphics and display hardware.

| View, clean ranges | History | Service P50 / P95 / P99 (ms) | P99 incl. queue (ms) | Late | Released / requests |
|---|---:|---:|---:|---:|---:|
| Clear | 120 ms | 1.04 / 1.82 / 7.63 | 7.63 | 0 | 1,660 / 1,680 |
| Clear | 280 ms | 1.04 / 2.02 / 10.31 | 14.06 | 21 | 1,639 / 1,680 |
| Both lost for 2 s | 120 ms | 0.55 / 1.85 / 5.47 | 5.47 | 0 | 884 / 1,680 |
| Both lost for 2 s | 280 ms | 0.56 / 2.30 / 7.72 | 7.72 | 16 | 880 / 1,680 |

Only four of the 16 late requests during the last condition would have produced output. The other twelve were already suppressed by the release rule. A P99 under 10 ms can coexist with missed deadlines. The clear view costs more because replay includes optical corrections.

At 280 ms with clear optics, capture-to-finish for the 80 admitted radio bursts was **77.42 / 297.03 / 303.29 ms** at P50/P95/P99. Only 63 reached an output on that request. For the 63, the corresponding capture-to-slot distribution was **90 / 150 / 150 ms**. The shorter tail reflects selection. The missed events are still in the [event table](../lab/results/RT-002/events.csv). Later states can retain their information.

## Decision for the next experiment

Use 120 ms as a bounded initial horizon for [[Device identity]] and test the combined service separately. Treat the comparison as a trade between recoverable information and deadlines. One Python trace does not qualify a processor. A physical test needs capture markers, synchronized receipt and render logs and a measured display transition for each device. [[Field protocol]]

[RT-001 accuracy](../lab/results/RT-001/summary.csv) · [RT-002 costs](../lab/results/RT-002/cost.csv) · [Latency distributions](../lab/results/RT-002/latency.csv) · [All requests](../lab/results/RT-002/ticks.csv) · [Configuration](../lab/results/RT-002/config.json)

[[Presentation time]] extends this timing test through a shared dispatcher and a two-device client.
