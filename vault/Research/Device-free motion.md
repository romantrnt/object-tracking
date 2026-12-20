*Radio    /    Device-free sensing    /    Public measurements*

# What moved in the room?

A receiver sees a sum of propagation paths. Even the simplest narrowband model contains a moving path length $\ell_j$ and a complex gain $\alpha_j$ for each reflection,

$$H_k(t)=\sum_j\alpha_j(t)\exp[-2\pi\mathrm i f_k\ell_j(t)/c]+\epsilon_k(t).$$

A person can change several terms at once. One magnitude vector does not say which object moved. The phase and direct time-of-flight observations in [[UWB]] and [[Phase continuity]] come from instrumented radios with known attachment and different measurement equations.

![[air-links.svg]]

*Figure 1. Each point at left represents one observed second in the empty test file. Training uses NB and testing uses NP. Right, balanced accuracy in percent rounded to the nearest integer for each direction. Rows give training and columns give test conditions. L is the corridor. N crosses walls. B is biquad and P is PIFA with reflector. A value printed as 100 can include an error.*

## One link changes

For each packet, divide its 52 amplitudes by their RMS, giving $u_t$. A common gain change then drops out. For lag $j$ form $d_j=\operatorname{median}_t\|u_t-u_{t-j}\|_2/\sqrt{52}$. If successive packets differ mainly by independent, stationary noise, a one-packet and a five-packet difference can have similar size. Smooth motion can separate those scales. This is a testable indicator with no distance units. Lags count packets. Gaps vary.

**Protocol**  [[50 A motion label]] defines usable windows. Use at most the first 55% of each file for fitting, omit a guard interval, then test complete windows starting at or beyond 60% of its full-slot count. Decisions wait for the window to close. Compare a higher-order-statistic empty P99 level on $d_5/d_1$, RSSI standard deviation and spectral variation, and a 128-tree Extra Trees model on 12 summaries. A second tree model fits a shorter prefix and calibrates its score on a disjoint empty prefix tail. Only source-link data set the levels.

| One second · NB → NP | Motion out of 499 | False out of 242 | False episodes | Balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| RSSI variation | 260 | 2 | 1 | 75.6% |
| Spectral variation | 266 | 140 | 49 | 47.7% |
| Lag ratio | 477 | 0 | 0 | 97.8% |
| Tree, threshold 0.5 | 497 | 94 | 42 | 80.4% |
| Tree, empty calibration | 497 | 110 | 43 | 77.1% |

The tree ranks moving windows above empty ones with ROC AUC 0.9948, yet marks 38.8% of these recorded empty seconds as motion. Forty-two distinct runs give 10.4 false starts per observed minute. The longest lasts 11 s. Reverse the transfer and that same rule yields 3 false seconds out of 242. The ratio detects 287/502 usable moving seconds in reverse with two more seconds unavailable. The longest miss lasts 22 s. Zero false positives in a single empty suffix is weak evidence for a new room.

Across the **12 directed changes** the one-second lag ratio averages 88.0% balanced accuracy, ranging from 63.7 to 99.1%. A 250 ms window gives 80.7% on average and a 4 s window 89.9%. Neither the window width nor the time left until its close measures physiological or network latency. The held suffix shares its capture session with the prefix. These are descriptive comparisons on four links. No independent building test is present.

## Could a room be identified?

Train on all five walking files, score walking with arm motion in five disjoint files, and reverse the roles. Only compare antennas within the same floor plan. One-second macro recall for the five NLOS room codes reaches 78.6% with NP in the forward direction and 83.1% in reverse. Changing the antenna gives 46.7–52.9% over four tests. Uniform choice gives 20%. Within the corridor, cross-antenna results span 25.6–29.9%. These are coarse locations along fixed links with a recording for each class. Session effects, people and activity are incompletely separated.

See [[52 Transfer across antennas]] for the actual outputs, [[51 Which movement]] for the independent second archive, and [[Sensor diversity]] for the information required to improve an existing pose.

[[Room transfer]] tests a different question on independent data, with entire rooms and participants omitted from training.

[[Blackout indicator]] tests whether even perfect knowledge of optical loss changes the wall output.

[[Local radio calibration]] varies only the threshold and measures what survives a change of radio hardware.

[[Joint score]] tests whether a high 3D keypoint score certifies the endpoint.

See [[Wireless sensing]] for what the chip exposes and why the input differs from a standardized presence event.

A still person tests a different failure mode. [[Presence by the clock]] compares timing, channel variation and false occupancy in two separately acquired sessions.
