*53  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does performance survive a new room and a new person?

**Design**  Keep each clip whole. [[51 Which movement]] established the code conflict and duplicate records. Evaluate the same two feature families on identical disjoint test sets. A random window split would allow pieces of the same action into both training and test. The static comparator tests what the average channel already carries.

**Execution**  `pytest -q tests/test_transfer.py && python src/trial_transfer.py && python src/air_plot.py`. Seed 12701, 98 fits. [Source](../lab/src/trial_transfer.py) · [diff](../lab/history/development/53a-trial-transfer.patch) · [test and fit log](../lab/history/development/53a-trial-transfer.log) · [figure change](../lab/history/development/53b-signal-figures.patch) · [plot source](../lab/src/air_plot.py) · [configuration](../lab/results/wifi/trials.json).

**Outcome**  [[Room transfer]] gives all four exclusions. Held-out repetitions score 80.46% using dynamics, joint site and participant exclusion 47.63%. Mean channel alone scores 72.58% and 14.09% respectively. It is easy to learn something that travels poorly.

**Audit**  [Exclusions](../lab/results/wifi/excluded.csv) · [every prediction](../lab/results/wifi/transfer-decisions.csv) · [fold sizes](../lab/results/wifi/transfer-folds.csv) · [all 32 cells per split](../lab/results/wifi/transfer-cells.csv) · [confusion by numeric code](../lab/results/wifi/transfer-confusion.csv) · [paired summary](../lab/results/wifi/transfer.csv).

**Next**  A person can move beside an unobstructed tool. Test the marginal utility of a perfect obstruction interval in [[When to publish a pose]] before asking whether a proxy for it has value.
