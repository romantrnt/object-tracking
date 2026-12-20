*13  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the test be repeated in the user interface?

A notebook may open with old output even when its kernel cannot run the code. The first [builder](../lab/history/development/13-notebooks.patch) executed clean kernels with nbclient, then [JupyterLab](../lab/history/development/13b-jupyter.patch) ran a copy in Chromium. Its first screen showed literal line breaks in the Markdown headings and a notification partly covered the last cell.

The [second pass](../lab/history/development/13c-cell-rendering.patch) fixed the headings, dismissed the optional news prompt on a disposable profile and cleared the saved outputs and execution counters **before** opening the test copy. The installed server ran `Run → Run All Cells`. The result matched the [dry run](../lab/history/development/13-notebooks.log). The kernels use local transport on this machine. The log notes that this default transport is unencrypted. Keep the server on loopback.

[Replay notebook](../lab/notebooks/01-Blackout.ipynb) · [First browser log](../lab/history/development/13b-jupyter.log) · [Clean execution](../lab/history/development/13c-clean.log) · [[Instrument gallery]]

```sh
python tools/workbooks.py 00 01
node tools/jupyter.cjs 01-Blackout
```

**Observation.** Across 216,036 exported fields the reconstruction passes the tolerance check. The third return still looks plausible at 13.18 mm in the separate 2.5 s stress example. At +48 ms it reaches 27.80 mm. The notebook independently computes a weighted covariance slope from the received positions and checks it against [[07 Refit]].

The hidden failure can be followed from the first-delivery mask to the full window in [[Release rule]].

**Next.** Test the same workflow with the geometry, filter, timestamps and fixture.
