*14  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Audit the drawings with another calculation

Each plot starts at a saved table or array. I kept the source website's blue, green, purple and amber assignments and the report's Roman typeface. The first [render](../lab/history/development/14-plates.log) failed because the installed Matplotlib freezes font descriptors. Replacing the descriptor instead of changing its weight in place fixed it. I then moved labels clear of the paired traces and raised contour contrast.

[Plot source](../lab/history/development/14-plates.patch) · [Font fix](../lab/history/development/14b-font-entry.patch) · [Successful render](../lab/history/development/14b-plates.log) · [Notebook code](../lab/history/development/14c-derivations.patch) · [Execution log](../lab/history/development/14c-derivations.log)

| New notebook | Independent test |
|---|---|
| [02](../lab/notebooks/02-Geometry.ipynb) | Differentiate a unit bearing in SymPy and recover 6,144 positions by normal equations |
| [03](../lab/notebooks/03-Square-root.ipynb) | Use a Joseph update with Gauss–Legendre integration of the reset |
| [04](../lab/notebooks/04-Late-packets.ipynb) | Start with sparse packets and recover the display trace |
| [05](../lab/notebooks/05-Bias.ipynb) | Resample paired hard-gate changes with a new seed, 839 |
| [06](../lab/notebooks/06-Mechanics.ipynb) | Integrate the MJCF directly and check both force components |

All six numbered experiments and the index executed with fresh kernels. I repeated 06 from cleared cells in JupyterLab. The maximum transverse force residual from a centred spin derivative is below $10^{-6}$ m/s². See [[Instrument gallery]].

```sh
python src/plates.py
python tools/workbooks.py
node tools/jupyter.cjs 06-Mechanics
```

Use [[Room and rays]] for the spatial bounds and [[Square root ESKF]] for the independent rotation check. The last notebook reads the fixture used in [[11 Fixtures]].

**Next.** Move from anonymous rays on a point to calibrated pixels on the eight labelled LEDs. Keep the nominal geometry separate from fit error.
