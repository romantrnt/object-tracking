*52  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does motion transfer better than a decision level?

**Hypothesis**  Dividing inter-packet differences at two time scales could suppress a common amplitude scale. Compare against RSSI, spectral spread, a trained classifier and a separately calibrated classifier. Hold out both temporal suffixes and changed antennas. Pulse quality and restrictions come from [[50 A motion label]].

**Run**  `pytest -q tests/test_air.py && python src/air.py` · seed 12701 for motion, 12702 or 12703 for zones. [Code](../lab/src/air.py) · [tests](../lab/tests/test_air.py) · [change](../lab/history/development/52a-air.patch) · [log](../lab/history/development/52a-air.log) · [configuration](../lab/results/wifi/air.json).

**Result**  The classifier with source-link cutoff 0.5 gives 99.1–100% balanced accuracy on the original link. Moving from the corridor PIFA to the through-wall PIFA causes 227/242 empty test seconds to be called motion. The lag ratio is less sensitive to that change but loses 52 consecutive moving seconds in one corridor-to-wall comparison. The label indicates the activity file throughout the interval. The archive cannot prove continuous physical motion in every window.

**Evidence**  [[Device-free motion]] gives the decision equation, plots, reversals and [all 240 rows](../lab/results/wifi/links.csv). [Every test window](../lab/results/wifi/decisions.csv) retains both availability and the decision. Missing windows have a blank score and a zero output. Use availability before computing conditional rates. [Regional counts](../lab/results/wifi/regions.csv) · [separate action-to-zone tests](../lab/results/wifi/zone-transfer.csv) · [five-way confusion](../lab/results/wifi/zone-confusion.csv).

**Next**  Test the site and person changes on a second chip family. Avoid pooling distinct hardware experiments into a single accuracy number.
