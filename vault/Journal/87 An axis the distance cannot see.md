*87  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# An axis the distance cannot see

**20 December 2026**    ·    Experimental records from another laboratory    ·    [[Check points]]    ·    [[Sources]]

A whole-room simulation predicts more error at points far from a compact reference set. Before extending that argument to measured data, can the exact frame and score be recovered on an independently qualified artifact?

### 01   Establish the sample

Read Salerno et al. [article](https://doi.org/10.1016/j.compind.2025.104430) and [v2 release](https://doi.org/10.17632/jxww2xj2dr.2). The repository PDF adds one cover page. Fig. 8, printed p. 8, specifies a triangle followed by 36 target pickups. The [marked copy](../lab/reading/Tooltip-2026.md#page-9) has ten annotations. The initial [text search](../lab/history/development/87a-fixture-qualification.log) crossed a line ending. Narrow the mark to a physical line and [check it again](../lab/history/development/87b-layout.log).

The archive initially returned an unavailable response. Individual file requests were refused. The official page subsequently offered **Download All**. The 20,511,944 byte ZIP contained 126 files whose individual SHA-256 values matched the public v2 catalog. [Verify a new download](../lab/experiments/metrology/fetch.py) against [the catalog](../lab/experiments/metrology/v2.json). Keep the identifiers and checksums. One stereo distance field reads `0mx`. Its classification as 0° at the larger setting follows the other five filenames for run 04 and the balanced design. This choice affects grouped results.

The [design](../lab/experiments/metrology/plan.md) fixes the checks for registration and the held-out positions before the first score. [Diff](../lab/history/development/87c-plan.patch) · [data check](../lab/history/development/87c-plan.log).

### 02   Three conventions

Eq. 2 prints $y=x\times z$. The drawing, the right-hand rule, Algorithm 2 and the inspected [release](https://doi.org/10.17632/jxww2xj2dr.2) support $y=z\times x$. The former reflects one coordinate and gives a determinant of −1. An independent orthogonal projection of the third reference vector also gives the latter. With the same reflection on the two sets of points the Euclidean distance is unchanged. The rotation used to direct a beam must still have determinant +1.

Eq. 8 defines measured minus qualified. The actual release returns the opposite difference, and its default loop prints just the third component for one directory. [TP-001](../lab/results/TP-001/setup.json) calls the inspected functions on all six directories. Across 4,320 targets the sum of their signed output and our measured-minus-qualified output is at most $1.14\times10^{-13}$ mm in any component. Changing the two observer frames independently leaves the local residuals unchanged.

`python experiments/metrology/paper.py TP-001`  ·  [Code](../lab/experiments/metrology/paper.py)  ·  [Edit](../lab/history/development/87d-datum.patch)  ·  [Log](../lab/history/development/87d-datum.log)  ·  [Per pickup](../lab/results/TP-001/triples.csv)  ·  [By geometry](../lab/results/TP-001/cells.csv).

### 03   Where rounding enters

Full precision produces small differences from the published table. Rounding each signed **qualified minus measured** result and each independently calculated distance to 0.01 mm before aggregation recovers all eight means and eight sample standard deviations in Table 4, plus all eight total sums of squares in Appendix A to the printed digits. Computing the distance from already rounded components fails this check. This reconstructs compatible arithmetic. The original statistical project is unavailable.

| External setup · 2,160 test points each | Table 4 mean | Table 5 expanded $U$ | Raw RMS | Raw P95 | Raw maximum |
|---|---:|---:|---:|---:|---:|
| HoloLens 2 · planar marker | 2.7111 | 5.071 | 3.350 | 6.490 | 15.690 |
| SR305 stereo · spheres | 4.1643 | 6.800 | 4.806 | 8.594 | 14.933 |

*All lengths in mm. These are repeated placements on a small fixture. Hardware, tracking algorithm, tool and trigger differ between setups. Neither result establishes continuous coverage or room accuracy.*

Seven of eight Table 5 values agree to three decimals using the printed inputs. HoloLens Z gives 3.009640 against 3.009 mm. The intervals allowed by rounding of the calibration and resolution terms overlap the reported interval. The text gives 4.981 mm for stereo X where the table and calculation give 4.891 mm. Use the table. **Expanded uncertainty with coverage factor two differs from the observed 95th percentile.**

`python experiments/metrology/tables.py TP-001 TT-001`  ·  [Diff](../lab/history/development/87e-tables.patch)  ·  [Log](../lab/history/development/87e-tables.log)  ·  [All eight checks](../lab/results/TT-001/compare.csv)  ·  [Alternate conventions](../lab/results/TP-001/paper.csv).

Next compare the directed frame with a proper rigid least-squares fit on exactly the same three observations. Keep every test seat separate from the control set.
