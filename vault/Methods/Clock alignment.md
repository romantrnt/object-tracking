*Calibration   /   Host seconds and device ticks*

# A delivery time can be precise and wrong

Assume the device counts seconds with a 12 ms initial offset, 75 ppm rate error, 30 μs timestamp noise and 10 μs quantization. A separate synchronization edge every 5 s is timestamped by the host with 40 μs standard deviation. Fit $t_h=a\,t_d+b$ using 25 edges through 120 s, then test on 6,000 later samples.

![[device-time.svg]]

*Fig. T3 · The shaded interval fits fixed models. The control based on receipt uses the same pulse indices with transport latency folded in. On the right the device gains a further 90 ppm after training. An eight-pulse fit uses only prior synchronization events.*

| Mapping | P95 absolute time error | At 4.5 m/s |
|---|---:|---:|
| Raw device | 25.280 ms | 113.76 mm |
| Offset only | 8.775 ms | 39.49 mm |
| Receipt fit | 12.233 ms | 55.05 mm |
| Independent pulses | 0.071 ms | 0.32 mm |
| Rate change, frozen fit | 5.160 ms | 23.22 mm |
| Rate change, recent pulses | 0.982 ms | 4.42 mm |

The last column is a first-order distance scale at a specified speed, $v|\delta t|$. It is not the output of the estimator. The receipt process adds 8 ms, gamma-distributed jitter of mean 3 ms and occasional 18 ms delays. Its offset is confounded with the mapping intercept. Fit clocks at both ends of long acquisitions and monitor residual slope. Keep capture, arrival and light times as distinct fields in [[Packet clocks]].

[Design](../lab/results/calibration/design.json) · [All device records](../lab/results/calibration/clock.csv) · [Held-out results](../lab/results/calibration/clock-summary.csv) · [Fit](../lab/src/calibration.py) · [[19 Calibration audit]] · [[Delayed fusion]]

[[Sweep observability]] isolates one shared station phase error after clock alignment.

[[Path order]] uses independent counter logs to test an elapsed-time pairing. The experiment exposes what an error score loses if the reference is chosen by proximity alone.
