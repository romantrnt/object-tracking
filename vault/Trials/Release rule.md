*Trial R   /   Additional onsets   ·   Seed 4108*

# The first point back is too soon to score

Suppose the output is hidden until three distinct optical delivery epochs arrive. The 33 original two-second gaps all pass the 20 mm tip criterion at that instant. They share a single path. Extend the gap, move its onset and require 100 ms of subsequent estimates to pass too.

![[return-test.svg]]

*Fig. R1 · Left, one gap from 4.322 to 6.822 s. Grey covers the next 100 ms after release. Right, failures over 64 extra phases of the same deterministic route. The red line tests tip error only.*

| Loss | Over 20 mm at release | Over 20 mm through +100 ms | Worst tip in window |
|---|---:|---:|---:|
| 1.5 s | 0 | 0 | 11.41 mm |
| 2.0 s | 0 | 0 | 17.02 mm |
| 2.5 s | 0 | 54 | 27.80 mm |
| 3.0 s | 19 | 64 | 45.25 mm |

The phase sweep samples 64 distinct 2 ms ticks between 1 and 8 seconds, excluding the original 33. The 100 ms window includes 51 emitted samples. A single breach fails a window. Counts are sensitive to the prescribed route, gains and waveform.

## Which state carries the error?

An intervention replaced one state component with its reference value at release. Perfect position still led to 58 failures after 2.5 s. Perfect velocity removed all 54. Truth injection is a diagnostic. [[06 State test]] records why the next prototype estimated velocity.

Use only received optical positions captured after the gap. Let $w_i=1/A_i^2$ for the two source amplitudes. Set $t_i$ to capture time in seconds. The weighted line slope is

$$
\hat v=\frac{\sum w_i(t_i-\bar t_w)z_i}{\sum w_i(t_i-\bar t_w)^2}.
$$

Inject it at the third delivery. At 2.5 s the worst tip peak fell to 17.10 mm and 0/64 failed. The worst wall peak was still 47.25 mm. At 3 s, 20/64 failed and the worst tip reached 23.54 mm. Waiting until the sixth delivery reduced the median velocity error but gave 64/64 failures on the longer gap. The state was already too far away when the change took effect.

**Decision.** Keep the intervention as a regression experiment. For a longer blackout, break the stroke, require a new identity and calibration check and validate reacquisition on a separate route. A short recovery does not erase a tracking outage.

[[Fixed gain replay]] · [[04 False restart]] · [[07 Refit]] · [Independent notebook](../lab/notebooks/01-Blackout.ipynb)  
[Onsets](../lab/results/timing/unseen_onsets.csv) · [Interventions](../lab/src/challenges.py) · [Causal fit](../lab/src/refit.py) · [All slope trials](../lab/results/timing/slope_trials.csv)

[[Stationary returns]] shows why an apparently quiet returned pose also needs an independent frame check.

[[Two hands on one clock]] finds accepted failures under image-level corner error and repeated visits.
