*29  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is diversity doing work, or are there just more measurements?

**Design A.** Reading [[Delayed fusion]] alone cannot decide this. Keep the inertial path, the marginal pose variance and the two-second scoring window fixed. Separate change of label, capture schedule, error correlation and coincidence of outages. Run 64 paired noise draws using `29643` and `29644`. Bootstrap by whole draw with seed `29645`.

~~~sh
python src/matched.py
python src/scalar.py
python src/solution_check.py
python src/diversity_plot.py
python tools/workbooks.py 00 16
~~~

Relabelling identical pose arrays changes every trace by exactly zero. Two synchronous 25 Hz streams beat one interleaved 50 Hz stream on 28/64 paired peaks. The paired median shift is +0.022 mm with a 95% interval [−0.033, +0.060]. Separating outages wins all 64 pairs at a fixed 50 surviving packets. The 80 ms age gate suppresses 930 ms under joint loss and zero under alternating loss.

[First change](../lab/history/development/29-matched.patch) · [Execution](../lab/history/development/29-matched.log) · [Input](../lab/results/diversity/pose-input.npz) · [Trace](../lab/results/diversity/pose-series.npz) · [Contrasts](../lab/results/diversity/pose-contrasts.csv)

![[diversity.svg]]

*Fig. 29 · Left, pose error at each tick. Right, a separate point reconstruction with four or six planned scalar constraints. No attitude is inferred from the latter.*

**Design B.** A pose label has no measurement physics. Compare two real observation operators, direction and distance. Use the 6,144 points and directions from [[05 Four rays]], plus range noise seed `29701`. Under the screen the hybrid returns 6,072 positions versus 5,376 for three bearings. Yet the three-bearing layout gives 5,199 positions within 20 mm against 3,290 for the hybrid.

**Numerical control.** Missing hybrid estimates have local rank three. A separate trust-region fit on the same starting guesses converges on all 72. Only one additional point passes. The initial solver limit mattered for availability, with little effect on useful yield. The first and second results remain separate.

[Operator comparison](../lab/history/development/29b-scalar.patch) · [Log](../lab/history/development/29b-scalar.log) · [Trust-region control](../lab/history/development/29c-solver-control.patch) · [Recovery log](../lab/history/development/29c-solver-control.log) · [Notebook change](../lab/history/development/29d-compare-book.patch) · [Execution](../lab/history/development/29d-compare-book.log) · [Notebook 16](../lab/notebooks/16-Diversity.ipynb)

**Decision.** [[Sensor diversity]] separates redundancy against noise from continuity during occlusion. A shared error can evade a simple consistency check. Next examine indistinguishable motion over time and evaluate which sensor outputs supply genuinely new information.
