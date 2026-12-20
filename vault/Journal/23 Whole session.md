*23  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a missing sample count as a success?

I populated the [original schema](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/observations.csv) with explicit synthetic rows from draw zero, then ran both [the source scorer](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/analysis.py) and an independent validator. Six groups and 2,520 rows cover clear operation, clean radio, imposed suppression, positive range bias, an unfinished final gap and missing wall observations. I alternated quaternion signs to test geodesic invariance.

**Parity.** All 32 groups of reported quantiles agree to the source's 0.001 output precision. The held case has zero tip breaches among 226 available samples. Its other 194 samples make the 1,940 ms gap a continuity failure. The last case passes the tip criterion with a synthetic 2 mm allowance while missing 84 wall comparisons. A wall requirement needs its own decision.

**Adversarial check.** Removing the 41st slot in memory makes the independent schedule-based test fail even though no delivered point changed. The original tool assumes the caller has already materialized every missing time. The [regression tests](../lab/tests/test_evaluate.py) also cover duplicates, partial hits, invalid times and malformed rotations.

**Unexpected observation.** Every dry-run case has a 311.88 mm full-session wall peak. Inspecting delivery bits locates it at the first 10 ms publication, before the first optical packet. I repeated all eight delayed policies on four evaluation windows. [[Cold start]] shows the difference.

```sh
python src/field.py
python src/readiness.py
python tools/workbooks.py 00 11
```

[Diff](../lab/history/development/23-field.patch) · [Checks](../lab/history/development/23-field.log) · [Original output](../lab/results/field/source-analysis.txt) · [Comparison](../lab/results/field/source-parity.csv) · [Removed slot](../lab/results/field/deleted-slot.json) · [Follow-up](../lab/history/development/23b-readiness.patch) · [Log](../lab/history/development/23b-readiness.log) · [[Field protocol]]

**Next.** Test the difference between an infinite diagnostic plane and a surveyed, bounded surface. A later renderer must keep invalid samples out of its strokes.
