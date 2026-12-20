*Trial D   /   Four asynchronous streams   ·   Seed 6319*

# What could be known before the next frame?

The 4.2 s experiment publishes every 10 ms. Normally two optical poses constrain the inertial state. During $[1.50,3.50)$ s keep zero, one or both optical streams, or replace them with delayed radio bursts. The gaps are imposed on capture. [[Packet clocks]] shows why a pose can still arrive exactly at gap onset.

![[paired-fusion.svg]]

*Fig. D1 · Left, a point per noise draw with a dashed equality line and a horizontal 20 mm criterion. Right, an individual line connects the same draw under two display policies. Bold endpoints are medians. Clean and biased cases share the same motion.*

| Inputs during gap | Median peak tip | Worst tip | Passes | Wall forecast |
|---|---:|---:|---:|---:|
| Both optical | 4.08 | 5.49 | 32 | 17.79 |
| IR alone | 4.19 | 5.47 | 32 | 18.35 |
| Lighthouse alone | 7.95 | 12.10 | 32 | 22.30 |
| IMU alone | 53.11 | 107.12 | 0 | 50.38 |
| Clean ranges | 31.00 | 56.14 | 1 | 40.01 |
| At receipt | 174.78 | 185.65 | 0 | 202.29 |
| Biased ranges | 332.97 | 367.33 | 0 | 222.57 |
| Biased with gate | 35.35 | 58.72 | 3 | 43.35 |

*Errors in mm. The IMU runs in all modes. Passes count 32 paired draws. Wall forecast is the median of maximum wall errors over the gap evaluated against truth 30 ms later. The receipt-time control applies every delayed input at delivery.*

## Delay, bias and the light from the display

For a display exposed after $\tau=0.03$ s, compare holding the current intersection with projecting $p+\tau v$ and $R\exp([\tau(\omega_m-b_g)]_\times)$. Reconstruct the tip and intersect the bounded plane in [[Frames and units]]. The assumed lag is fixed. No projector latency was measured.

Clean ranges lower the tip peak in 28/32 draws. The median paired difference is −22.38 mm with a bootstrap interval [−30.37, −11.27] mm. Predicting the spot improves all 32 clean trials, with median wall peaks moving from 193.60 to 40.01 mm. With the offset on N1 and N5, the median moves from 182.07 to 222.57 mm and all 32 worsen. A forecast multiplies the consequences of an incorrect state.

The [raw captures](../lab/results/raw/chain_sensors.npz) and [truth](../lab/results/raw/chain_truth.npz) are stored separately. The [replay](../lab/src/navigation.py) receives only sensors and a plan. The [notebook](../lab/notebooks/04-Late-packets.ipynb) recovers all 420 emissions of draw zero, including its projected spot.

[Original chain](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/chain.py) · [Independent plans](../lab/results/chain/plans.json) · [Peaks](../lab/results/chain/draws.csv) · [Pairing](../lab/results/chain/paired.csv) · [Parity](../lab/results/chain/against_source.csv)  
[[09 Parity]] · [[12 Recording]] · [[Weak bias]]

The application boundary is tested in [[OSC receiver]]. The distinct endpoint and smoothness objectives appear in [[Display prediction]].

[[One extra block]] keeps the first 32 IMU and radio draws, doubles the sample size and changes only the surviving reference. [[Two gyroscopes]] tests the assumption that the block remains registered.

**Finite histories.** [[71 One range burst]] isolates individual corrections. [[Replay cost]] limits how much replay fits before the next request.
