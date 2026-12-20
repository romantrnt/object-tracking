*Trial F   /   Choosing a denominator*

# The first optical packet arrives at 30 ms

The headline [[Delayed fusion]] rows ask what happens during a specific two-second gap. Full-session scoring asks an additional question. At 10 and 20 ms a noisy prior and inertial observations already produce an answer, although neither optical pose has arrived.

![[cold-start.svg]]

*Fig. F1 · Thirty-two visible trials over the first 200 ms. Individual traces are grey, draw zero is blue. The dotted rules locate the first IR receipt at 30 ms and the first Lighthouse receipt at 60 ms. The red line is a tip criterion.*

| Scored window, both optical streams | Tip passes | Worst tip | Worst forecast wall |
|---|---:|---:|---:|
| Entire 4.2 s emission record | 26/32 | 31.36 mm | 311.88 mm |
| From the first IR delivery | 32/32 | 11.28 mm | 48.90 mm |
| From the first of each | 32/32 | 8.49 mm | 37.07 mm |

The 10 ms publication of draw zero has 3.46° attitude error. With the first IR correction this drops to 0.36°. The forecast wall error falls from 311.88 to 7.69 mm. A tip-only pass cannot certify the display. See [the trace](../lab/results/chain/visible.csv) and [all 32 window comparisons](../lab/results/field/readiness.csv).

**Decision.** Define an acquisition phase and an explicit ready event before requesting a stroke. Record time to ready. If the claimed tracking window starts at power-on, every held sample inside it is unavailable. Re-labelling startup after seeing the outcome changes the test. The same distinction applies at [[Release rule|reacquisition]].

[[23 Whole session]] · [Executed checks](../lab/notebooks/11-Field-check.ipynb) · [[Field protocol]] · [[Packet clocks]]
