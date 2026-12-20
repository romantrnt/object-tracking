*62  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Which results can the reader reconstruct in one session?

**Capability.** The reader should be able to change a threshold, swap a scoring time and test a proposed input without running the entire study. Seven linked chapters now span independent classifier fitting, measured data, synthetic inputs and the geometry of a score.

**Commands.** `python tools/workbooks.py 00 29 30 31 32 33 34 35`, then `python tools/install_books.py`. [Patch](../lab/history/development/62a-wireless-books.patch) · [Executed cells](../lab/history/development/62a-wireless-books.log) · [Notebook index](../lab/notebooks/00-Index.ipynb). The installer checks the old hash before replacing an unmodified generated copy. The archival notebooks remain on the SSD. Kernels are local. The client reported a TCP transport warning, so keep the notebook server on loopback.

**Independent checks.** [29](../lab/notebooks/29-Channel.ipynb) refits the source tree and 119-slot cut. [30](../lab/notebooks/30-Transfer.ipynb) resamples four sites and eight participant codes. [31](../lab/notebooks/31-Cue.ipynb) reconstructs the release decisions in [[Blackout indicator]]. [32](../lab/notebooks/32-Presence.ipynb) learns the schedule. [33](../lab/notebooks/33-Prism.ipynb) reads the real anomalous cluster and verifies the likelihood. [34](../lab/notebooks/34-Empty.ipynb) compares 500 matched instants and counts 2,605 spurious positions when the null class is absent. [35](../lab/notebooks/35-Landmarks.ipynb) checks [[Joint score]] without a learned pose.

**Application check.** `node tools/jupyter.cjs 29-Channel 31-Cue 33-Prism 34-Empty` opened copies with the installed JupyterLab, invoked Run All Cells and checked numerical output text and absence of errors. [Log](../lab/history/development/62b-views.log) · [[Instrument gallery|Screens 24–27]]. The numerical source remains English. Public results require parallel language and figure checks before release.
