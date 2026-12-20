*35  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a range agree with a bad prediction?

**Hypothesis.** A gate can mask a plausible bad measurement and reject a good one when the prior is already displaced. [[Weak bias]] varied the amplitude of a fixed pair. Add an exact [counterexample](../lab/results/clusters/masking.csv). Then test six directional templates against shuffled and held-out faults.

```sh
export OT_RUN=dev
. tools/env.sh
python -m pytest -q -p no:cacheprovider tests/test_clusters.py
python src/clusters.py
python src/cluster_holdout.py
python src/cluster_plot.py
```

**Design.** [First implementation](../lab/history/development/35-cluster-order.patch) · [log](../lab/history/development/35-cluster-order.log). A 50 ms delivery gap allows a simpler replay schedule with no other external events inside it. Verify every state at the endpoint and all published tips and scalar gate decisions against the general event engine. Seeds 121903, 498248, 323099 respectively generate sensors, positive excesses and permutations. Shuffling entire histories preserves persistence. A face rule looks for positive shifts across four stations. It needs no fault labels.

**Result.** The displaced prior rejected four clean stations and used all four perturbed ones. With joint faults the geometric rule improved 218/256 peak errors relative to ordinary 3σ. Yet only four full gaps passed. The retained scalar statistic was 1.009 while empirical state coverage was 87.9%. [[Correlated faults]] contains figures, intervals, and the nominal versus actual noise comparison.

**Challenge.** Keep the threshold fixed in [five additional interventions](../lab/history/development/35e-other-faults.patch) with fresh sensor seed 307057 and fault seed 267729. A [pandas variable lookup failed](../lab/history/development/35e-other-faults.log) in the comparison after all 25 groups had saved. [Use explicit column masks](../lab/history/development/35f-compare-pairs.patch) and compute only the outstanding [paired comparisons](../lab/history/development/35f-compare-pairs.log). The [figures](../lab/history/development/35h-gate-plots.patch) show positive transfer to a different wall and a reversal with all nine links perturbed.

**A second measurement model.** [UTIL](../lab/reading/UTIL.md) describes a difference of distances. [A repeated phrase](../lab/history/development/35b-util-source.log) required a unique [clock annotation](../lab/history/development/35c-clock-lines.patch). Read the [official release directory](../lab/history/development/35d-util-index.log) first. Fetch the [selected compression blocks](../lab/history/development/35g-util-real.patch) with `python tools/public_util.py --data`. The [receipt](../lab/history/development/35g-util-real.log) records verified member counts. Keep flight observations separate from the positive single-range test.

**Next.** Compare multiple bias hypotheses without committing to one face. Check which signs survive differencing before applying any such model to real data.
