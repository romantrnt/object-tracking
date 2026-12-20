*Method   /   Rust, WebAssembly and Python*

# A smaller peak can arrive too late

The browser follows a **tip** along a prescribed twelve-second path. Its 2 ms state comprises six pose coordinates, six rates and optical age. The initial tip is known. Each channel can be suppressed separately. Use the [installed experiment](../lab/reference/simulator.html?lang=en&moment=radio#fusion) and the measured export procedure in [[02 WASM export]].

![[first-crossing.svg]]

*Fig. T2 · The interval 4–6 s removes both optical streams. Grey shows the output hold. The right panel expands the first crossings. Short purple ticks mark accepted radio corrections. The code still evaluates hidden state during a hold.*

## Rebuild the correction

The synthetic sinusoid depends on capture tick $i$, coordinate $j$ and source $k$. Its phase is $0.047i+5.2j+1.8k$. The angular amplitude uses a factor of 0.26. At each eligible capture time form $r_j=z_j-\hat x_j$. Update $\hat x_j$ by $\alpha r_j$ and, for translation only, velocity by $\beta r_j/T$ with $T$ the sensor period.

| Channel | Amplitude | Position gain | Velocity gain | Delay |
|---|---:|---:|---:|---:|
| [[IR cameras]] | 4 mm | .68 | .027 | 8 ms |
| [[Lighthouse]] | 7 mm | .39 | .019 | 12 ms |
| [[UWB]] | 105 mm | .055 | 0 | 48 ms |

The XYZ radio fix at 20 Hz acts only when optical age at **capture** is at least 24 ms. Each axis must satisfy $|r_j|\le0.4$ m. It cannot refresh optical age. A capture at 4.050 s produces the first accepted radio correction at 4.098 s. The exported age at delivery is 106 ms.

I propagated errors about the analytic path in Python. Exact inertial increments cancel against reference changes whenever the simulated IMU is enabled. A ring holds errors and ages. The replay invariant is the same as in [[Packet clocks]]. This implementation reconstructs every browser column within $8.8\times10^{-11}$ in the stored units.

## Three tests of output quality

| Optical loss | First >20 mm | Peak tip | Peak plane error |
|---|---:|---:|---:|
| With radio | 4.198 s | 330.94 mm | 657.97 mm |
| Without radio | 4.232 s | 605.89 mm | 1,001.23 mm |

The age rule suppresses output above 80 ms. It holds from 4.074 s until 6.008 s, for 1.934 s. The first visible point still has 97.00 mm tip error and 192.91 mm plane error with radio. A peak, first passage and safe reacquisition therefore answer different questions. [[Release rule]] changes the success criterion to a forward window.

[Source correction](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/lib.rs) · [Ring implementation](../lab/src/timing.py) · [Browser record](../lab/results/browser/installed-blackout.csv) · [All masks](../lab/results/timing/subsets.csv) · [Event ledger](../lab/results/timing/events.csv) · [Discrepancies](../lab/results/timing/validation.json) · [[03 Replay]]
