*37  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# What survives a change of radio observable?

The [[Positive range mixture]] assigns excess delay to each simulated range. A difference can take either sign. Test that boundary with the public [UTIL measurements](https://learnsyslab.github.io/util-uwb-dataset/) from Zhao et al. and then estimate the moving antenna without using the optical trajectory as input. This is a secondary analysis of existing physical data.

## One survey, two clocks

The [archive inventory](../lab/history/development/35d-util-index.log) and [selection](../lab/history/development/35g-util-real.log) retain every constellation 4 flight and every static identification case. The [reader](../lab/tools/public_util.py) checks the original CRCs, [records decoded SHA-256](../lab/provenance/catalog/util-data.json) and keeps 236 files on this disk. Use `python tools/public_util.py --data` only to populate an empty cache. No random seed is needed.

The [first import](../lab/history/development/37-difference.log) expected a numeric filename suffix. The clear record `los-data` has none. [Correct the parser](../lab/history/development/37b-los-record.patch) and rerun [both directions and all 39 flights](../lab/history/development/37b-los-record.log). Compare the [clock conversion](../lab/provenance/catalog/util-script-links.json) with [Table 3 and the descriptions on pp. 7–8](../lab/reading/UTIL.md). The time scale follows the writer. The [revised annotation](../lab/history/development/37e-clock-units.patch) retains that discrepancy. [[Signed radio data]] explains the −272 mm metal result.

## The solution that should have been withheld

1. [Fixed work](../lab/history/development/37c-radio-windows.patch) gave [large last steps](../lab/history/development/37c-radio-windows.log). A fixed iteration count concealed unfinished fits. Add [backtracking and a 0.1 mm step test](../lab/history/development/37d-step-check.patch) at both ends, with 80 iterations at most. [Results](../lab/history/development/37d-step-check.log) include 45 iteration failures and 28 missing robust fits. Independent SciPy checks on 195 slots per method test local convergence only.
2. Even with a small step, trial 3 mode 3 trajectory 1 placed a tag 15.44 m from its reference. [Reopen the cost surface and check survey bounds](../lab/history/development/37f-room-guard.log). A box alone misses large in-room failures. [Two initializations](../lab/history/development/37g-two-starts.patch) select a lower-cost solution in [478 slots](../lab/history/development/37g-two-starts.log). This is a change after seeing the peak.
3. [[Closure test]] tests a different failure. The complete ring can agree at the wrong position. [Figures](../lab/history/development/37h-flight-plots.patch), [kernel](../lab/history/development/37i-flight-kernel.log) and [viewer](../lab/history/development/37j-flight-view.log) provide three checks. In [chapter 23](../lab/notebooks/23-Flight.ipynb), reconstruct $Rr$ by cross products and recompute the cycle medians directly.

```bash
export OT_RUN=dev
. tools/env.sh
for name in tdoa tdoa_windows tdoa_refine tdoa_guard tdoa_dual tdoa_plot flight_view
do python "src/$name.py" || break
done
python tools/workbooks.py 00 23
bash open.sh flight
```

**Next.** Retain raw signed histories. Test whether independent geometry can expose a similar false agreement among optical identities in [[Identity loss]].
