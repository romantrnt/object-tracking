*02  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the local app export the same run?

**Test.** Read the installed desktop entry, open its local HTML and the separate Git release in Chromium with network access disabled. A binary hash check alone cannot verify the controls. Use the bookmarked first UWB correction and the browser's own export button.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
node tools/simulator.cjs
```

Both editions opened paused at 4.098 s. A 20 ms step reached 4.118 s. When the delay changed from 48 to 50 ms, the selected capture stayed at 4.050 s and receipt moved to 4.100 s. No JavaScript errors occurred. The two CSVs contain **6,001 samples × 36 fields** each. The maximum absolute difference was below $9\times10^{-13}$ in the wall error column.

[Installed export](../lab/results/browser/installed-blackout.csv) · [Git export](../lab/results/browser/commit-blackout.csv) · [Test log](../lab/history/development/02-browser.log) · [Code change](../lab/history/development/02-browser.patch)

**Figure design.** The [light screen](../Figures/simulator-light.png), [dark screen](../Figures/simulator-dark.png), [site CSS](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/style.css) and [report drawing code](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/report.py) give the typography and colour key. Pages 31 and 53 place delivery marks on horizontal lanes. Use labelled lanes even when colours differ. Each plot needs its own units and time origin.

The six pose coordinates in the export use the tip convention from [[Frames and units]]. [[Fixed gain replay]] reconstructs the same channels independently.

**Next.** Implement the fixed-gain model in error coordinates, then compare each publication to the exported values. This isolates timing mistakes that aggregate peaks can hide.
