*Host measurements and simulated motion    /    DT-001 · DX-001*    ·    [[Replay cost]]    ·    [[Two independent outputs]]

# How old is the point at the wall?

A filter can estimate the right pose for the wrong instant. In this test there are four clocks. The observation has a capture time. Its delivery puts it into one of two histories. The serial worker then finishes a request. The application consumes the result at a scheduled time. Only the worker service time was measured on a machine.

![[two-deadlines.svg]]

*The left panel is cumulative. Green survives the deadline. Orange is fresh but late. Grey is current only at the producer. Blank space to 100% represents acquisition. The right panel pools both IDs to show timing sensitivity on a fixed common set per display horizon. See below for the separate scores.*

## Pay for replay once

DT-001 used one Python worker at 100 requests per second. The worker routes both histories, fuses observations, serializes two responses and validates them once. I measured individual service durations, then reconstructed FIFO finish time as $f_k=\max(t_k,f_{k-1})+s_k$. A late response or stale evidence at $t_k+10$ ms becomes explicitly unavailable. The independent deadline guard is simulated and its cost excluded.

| Clear view, 3,200 requests each | P50 / P95 / P99 finish, ms | Both current at producer | Still fresh at +10 ms | Both delivered |
|---|---|---:|---:|---:|
| Staggered deliveries | 5.40 / 12.14 / 15.37 | 3,160 | 1,580 | 1,360 |
| Fast optics | 5.37 / 12.29 / 15.56 | 3,164 | 3,164 | 2,795 |
| Fast, selective radio | 2.58 / 4.00 / 4.65 | 3,164 | 3,164 | 3,164 |

In the first case the camera takes 10 and 20 ms for the two results. Sweeps take 20 ms. In the second both optical paths deliver within 10 ms. In the third the receiver skips processing an arriving range when its previous optical capture is at most 40 ms old. Both tags still occupy their radio slots. The selective rule was chosen for this schedule. It could suppress useful measurements when optics are biased.

A second device still costs time. With fast selective fusion P99 was 2.61 ms for OT-17 alone, 2.28 ms for OT-42 alone and 4.65 ms for both. Under mixed optical loss those figures rose to 5.96, 5.93 and 9.37 ms. The latter trace had 12 missed deadlines. Of 3,200 requests, 1,692 retained two current responses. Measured service combined with modeled capture delays yields P50 / P95 / P99 capture-to-finish times of 13.13 / 14.88 / 16.78 ms for used camera arrivals and 55.41 / 98.45 / 99.94 ms for processed ranges. A processed packet can still fail its residual gate.

[Service and wait](../lab/results/DT-001/latency.csv) · [by arrival](../lab/results/DT-001/packet-cost.csv) · [two IDs](../lab/results/DT-001/delivery.csv) · [joint](../lab/results/DT-001/joint.csv) · [reader decisions](../lab/results/DT-001/reader.csv.gz) · [visit trace](../lab/results/DT-001/first-select.jsonl.gz)

## Predict to the same instant that will be scored

DX-001 uses 32 draws and scores the scheduled display **before** machine-specific deadline losses. Hold the estimate or advance its centre with estimated velocity and its attitude with the most recent measured gyro sample. In room coordinates,

$$\hat p(t+h)=\hat p(t)+\hat v(t)h,\qquad
\hat R(t+h)=\hat R(t)\exp([\omega_m(t)]_\times h).$$

Recompute the tip, axis and finite wall hit from that pose. This predictor omits gyro bias correction and acceleration. Evaluate only samples that still have current status on use. Cancel pending output when a visit changes. Censor the last request if the display would fall outside the recorded interval.

| Mixed loss, selective radio | OT-17 | OT-42 |
|---|---:|---:|
| Present display opportunities, +10 ms | 25,568 | 25,568 |
| Eligible at +10 ms | 13,504 | 17,024 |
| Wrong when held | 184 | 176 |
| Wrong with 10 ms forecast | 4 | 5 |
| Maximum forecast tip error, mm | 23.15 | 24.61 |
| Maximum forecast wall error, mm | 36.48 | 39.33 |
| Eligible at +20 ms | 6,752 | 8,512 |
| Wrong when held | 2,963 | 4,745 |
| Wrong with 10 ms forecast | 97 | 92 |
| Wrong with 20 ms forecast | 3 | 3 |

Wrong means a centre or tip error over 20 mm, or no wall hit within the exploratory 50 mm budget. All three forecasts use the same eligible subset at a fixed display time. A longer horizon removes more samples on freshness alone. In each asymmetric return test, the presentation guard cancelled two pending draws per noise realization for the departing device. Its continuous partner kept the same scores as in the mixed-loss trace.

Selective processing retained a median hidden peak of 39.21 / 47.31 mm through the two-second gap, compared with 39.24 / 47.16 mm when processing every arriving range. This qualitative result warrants a physical time-of-light test. It supplies no maximum guarantee. Measure clock error, shutter, decode, transport and display response separately in [[Field protocol]]. [[Display prediction]] tests faster changes in direction.

[Per draw](../lab/results/DX-001/per-draw.csv) · [summary](../lab/results/DX-001/summary.csv) · [joint availability](../lab/results/DX-001/joint.csv) · [wall positions](../lab/results/DX-001/scheduled.csv.gz) · [processing budget](../lab/results/DX-001/work.csv) · [[78 The point at presentation]]

**Where the nine remaining errors occur.** [[One signal for two tools]] aligns each one against the loss intervals. [[Check points]] tests both local guards after a common frame error.
