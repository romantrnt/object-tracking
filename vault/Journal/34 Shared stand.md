*34  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a steady hold hide a shifted frame?

**Question.** [[30 Stationary data]] lacked a simultaneous reference. Could repositioning alone explain the next experiment? Follow [Niehorster, Li and Lappe](https://doi.org/10.1177/2041669517708205) through their six comparisons in Figs. 8–13. The publisher endpoint was unavailable. The [open PMC copy](../lab/provenance/catalog/vive-oa.json) and [Zenodo archive](../lab/provenance/catalog/vive-data.json) give licensed originals. [Reading notes](../lab/history/development/34-vive-source.patch).

**Implementation.** The [first pass](../lab/history/development/34b-vive-returns.patch) reads both MAT variants directly. Follow the paired lengths without registering the devices to each other. Preserve all frames and both locations in the archive, selecting only the ten returns to (3,1) for Fig. 9. [Output](../lab/history/development/34b-vive-returns.log). No generated noise.

```sh
export OT_RUN=dev
. tools/env.sh
python src/vive.py
python src/returns_check.py
python -m pytest -q -p no:cacheprovider tests/test_balls.py
python src/vive_plot.py
python tools/workbooks.py 00 21
```

**Discrepancy.** Four of five [caption checks](../lab/results/vive/captions.csv) matched. The Fig. 11c trial number did not. Read the original MAT file separately in Octave. Trial 19 uniquely matches all five values printed for trial 18. Both are retained. [Index and radius code](../lab/history/development/34c-radius.patch) · [Octave result](../lab/history/development/34c-radius.log) · [Highlighted paper](../lab/reading/Vive-2017.md#page-16). All 450 samples in each simultaneous trial carry the same recorded timestamp. This blocks a latency inference.

**Revision.** A graph of compatible pairs gives an upper bound. It admitted four in Fig. 11c but even the best four require a 20.433 mm ball. The [updated table and figures](../lab/history/development/34d-paired-plots.patch) distinguish the exact geometric count from the pair bound. Unit tests cover a regular tetrahedron and collinear duplicates. [Checks](../lab/history/development/34d-paired-plots.log) · [21-Reentry](../lab/notebooks/21-Reentry.ipynb).

**Result.** The paired instruments reported 817.35 and 5.41 mm between trials 3 and 5. The fixed-stand comparison with cloth separately needs a 54.66 mm radius to contain all twenty means. [[Paired returns]] records the original equipment, conditions and limits. Require a frame check and an independent reference channel in [[Field protocol]].

**Next.** Return to the estimator with controlled range faults where the truth, simultaneity and error signs are known.
