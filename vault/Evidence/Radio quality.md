*Secondary analysis   /   Static UWB   ·   [[Sources]]*

# A score of 99 can accompany metres of error

An unobstructed layout put **10,989 of 19,087** logged results within 20 mm horizontally. Only **275** met the same radius in three dimensions. In a difficult layout, a median quality of 99 accompanied a median horizontal error of **4.756 m**. The score does not provide a transferable confidence radius.

![[radio-quality.svg]]

*Fig. E3 · Left, medians among available positions. Right, fractions of all logged events, with the spatial successes drawn over the horizontal successes. The red line is the 20 mm target. Each event enters once even when four ranges repeat its coordinates. Derived from [A. Moragrega, 2022](https://doi.org/10.5281/zenodo.5996710), CC BY 4.0.*

## What the tripod measures

The DWM1001 tag remained at FLOOR7. The reference spreadsheet gives $(3.277,\ 4.2934,\ 0)$ m and a tripod height of 1.673 m. I used the stated height for XYZ and kept the horizontal comparison separate. The authors checked **horizontal** performance during setup. Any height datum, antenna offset or frame mismatch would affect the added 3D comparison. There was no independent moving tip or orientation reference.

The [62 files](../lab/results/radio-data/by-file.csv) contain 361,248 range rows. Distinct timestamps give **95,915** events with 89,823 reported positions. A disabled flag leaves a missing position in the event table. Three enabled positions have no score. Keep those in the position analysis. The sampling intervals vary. A count of logged events cannot establish elapsed time without service. Dates and successive samples within a session are dependent.

| Layout | Propagation in Table 1 | Reported / logged | Median XY, mm | Median XYZ, mm | XY within 20 mm |
|---|---|---:|---:|---:|---:|
| B | Clear, four | 19,087 / 19,087 | 16.9 | 277.8 | 10,989 |
| D | Clear, four | 14,231 / 14,231 | 77.5 | 245.6 | 0 |
| C1 | Soft obstruction, four | 12,220 / 12,220 | 54.5 | 534.2 | 207 |
| C2 | Soft obstruction, four | 10,801 / 10,801 | 165.6 | 422.0 | 0 |
| A1 | Hard obstruction, three | 17,132 / 17,132 | 119.0 | 1,407.1 | 0 |
| A2 | Two obstructed of four | 10,590 / 10,590 | 1,057.8 | 2,411.9 | 0 |
| A3 | Hard obstruction, three | 5,267 / 5,267 | 4,755.8 | 5,814.9 | 0 |
| A4 | Three obstructed of four | 495 / 6,587 | 587.2 | 958.8 | 0 |

## A threshold selects the installation

![[radio-layout.svg]]

*Fig. E4 · The same wall mounts can belong to several layouts. Markers at identical positions overlap. Right, one point per recorded score and setup. Symbol area grows with the square root of its frequency relative to the largest group in that setup. Dashed line at 90, dotted line at 20 mm. Same data and licence as Fig. E3.*

At $q\ge90$, 14,212 D events and 5,253 A3 events survive. None of these **19,465** estimates lies within 20 mm horizontally. For a different target, 13,759 of the selected D events meet 100 mm horizontally, and zero A3 events do. Condition B contributes no high scores. This demonstrates the failure of a universal threshold here. It cannot establish that an individual score causes error. The [four dates for B](../lab/results/radio-data/by-date.csv) range from 28.6% to 72.7% horizontal success at 20 mm.

For unit independent range noise the rows of $H$ are $(s-a_i)^T/\|s-a_i\|$. The XYZ dilution $\sqrt{\sum_j \sigma_j(H)^{-2}}$ is 7.18 in B, 270 in A3, and unbounded for A4 and C2. With known height, the two-column control gives 1.01 in B. This local sensitivity omits bias, alternate solutions, receiver filtering and survey error. Weak height geometry deserves a separate test. [[Sensor diversity]] changes one variable at a time in simulation.

**Assignment check.** The site sketches give locations without a reliable per-file device-to-mount key. On 95,902 full sets, sorting measured and expected ranges separately minimizes squared discrepancy over permutations. This gives a lower bound on range RMS. Mean signed excess is invariant to permutation. Its event median is −51.8 mm in B, +325.1 in A1, +393.5 in A3 and −8.0 in A4. A scene label alone does not identify the sign of an individual path error. Compare [[Weak bias]].

## What changes the architecture

[Jiang, Dellaert and Dhekne](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf) used three helmet tags, 25 Hz custom ranging, 833 Hz inertial data and eight anchors in a 7 × 9 m room. The OptiTrack comparison occupied about 4 × 4 m. The position P90 below 10 cm concerns most activities **after post-processing**. Their online result is **12–17 cm** (Fig. 7). The reported roughly 10 ms covers optimization. Their five-degree orientation statement does not certify each online trajectory, the wall or a single antenna. Fig. 9 also shows low confidence in the optical reference. Record the reference validity in [[Field protocol]]. A multi-tag graph is a useful comparator with its own schedule, packaging and initialization.

A wireless magnetic alternative changes the failure mode. The [LIBERTY LATUS brochure](https://files.polhemus.com/production/downloads/LIBERTY_LATUS_brochure_1.pdf) lists approximately 2.44 m diameter per receptor, up to 16 receptors, 188 Hz with 1–8 markers and 94 Hz with 9–12. The 79.4 g marker and approximately 5 ms product latency have separate implications for the grip and the display. Even sixteen ideal disks of radius 1.22 m sum to 74.8 m² before overlap. Treat that footprint as a screening calculation under a circular model. The 0.1 inch and 0.5° figures concern one receptor and marker at 30 inches. The same document gives typical installation-dependent values of 1–3 inches and 1–3°, with a metal sensitivity warning. There is no surveyed magnetic result here.

[[33 Quality and range]] · [20-Radio](../lab/notebooks/20-Radio.ipynb) · [Epochs](../lab/results/radio-data/epochs.csv) · [Geometry](../lab/results/radio-data/geometry.csv) · [Threshold sweep](../lab/results/radio-data/quality.csv) · [Layout totals](../lab/results/radio-data/by-setup.csv) · [Units and checksums](../lab/results/radio-data/provenance.json)

The phase experiment in [[Path order]] uses another observable and an externally specified initial location. The same error threshold plays a different role there.
