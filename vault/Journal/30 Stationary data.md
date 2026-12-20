*30  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does low frame jitter justify starting the stroke?

**Basis.** The public [GitLab dataset](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084) contains a fixed cover experiment and separate axis measurements. The [archive](https://doi.org/10.5281/zenodo.23338806) is licensed CC BY 4.0 for data and results. Verified the 65 supplied checksums and independently decoded the original CSV rows. Used the original tracker-to-tip transform and paired distances. A global best fit would conceal the offset under test.

`OT_RUN=dev` · source `162d9f7` · no random draws. [Source and command changes](../lab/history/development/30-stylus.patch) · [execution](../lab/history/development/30-stylus.log) · [reader](../lab/src/stylus.py).

```sh
export OT_RUN=dev
. tools/env.sh
python src/stylus.py
python src/stylus_plot.py
python tools/workbooks.py 00 18
```

**Observation.** The independent calculation agrees with the archived setup means, slopes, fixed-length spreads and return diameter. The lower bound on maximum error given a fixed point is 97.611 mm. Removing any single return leaves at least 88.922 mm. The August data show a median 0.765 lag-one correlation. [[Stationary returns]] gives the derivation, [tables](../lab/results/stylus) and conditions.

**Failure and repair.** The plotting code attempted an in-place sort of a read-only pandas view. [Original error](../lab/history/development/30b-return-figures.log) · [change](../lab/history/development/30c-read-only-fix.patch) · [successful execution](../lab/history/development/30c-read-only-fix.log). Sorting a new array leaves the measurements unchanged. [18-Returns](../lab/notebooks/18-Returns.ipynb) rechecks the enclosing radius directly from the compressed measurements. Both [return](../lab/results/figures/return-spread.svg) and [scale](../lab/results/figures/station-scale.svg) plates were inspected.

**Next.** Test how a filter can become overconfident if many pose reports share information. Keep measured dependence distinct from the cause assumed in a simulation. Preserve a pre-cover frame reference in [[Field protocol]].
