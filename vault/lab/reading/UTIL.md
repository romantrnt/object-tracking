*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# W. Zhao, A. Goudar, X. Qiao and A. P. Schoellig. UTIL: An Ultra-Wideband Time-Difference-of-Arrival Indoor Localization Dataset. IJRR 43(10), 1443–1456. Preprint arXiv:2203.14471v6, 2024.

[Source document](https://arxiv.org/pdf/2203.14471)    ·    12 pages    ·    10 highlights

Open author preprint on arXiv, private annotated reading copy. Separate public dataset release, no redistribution licence assumed.

Identify signed range differences, tag lever, survey, clocks, simultaneous obstruction and coverage. Treat different flight conditions separately.

## Where the evidence applies

### Page 3

**[p. 3](https://arxiv.org/pdf/2203.14471#page=3)    ·    Section 3.1**  
Centralized and decentralized schedules have different clock dependencies. Do not treat these as independent absolute ranges.

### Page 4

**[p. 4](https://arxiv.org/pdf/2203.14471#page=4)    ·    Section 3.2, Fig. 3 and Eqs. 1–2**  
For anchors i then j use distance to j minus distance to i. Positive transit delay can produce either sign after differencing.

### Page 5

**[p. 5](https://arxiv.org/pdf/2203.14471#page=5)    ·    Section 4.2, Eq. 3**  
Signal metrics reflect received conditions. They are not a calibrated position confidence radius.

### Page 6

**[p. 6](https://arxiv.org/pdf/2203.14471#page=6)    ·    Section 4.3.1**  
Six marker registration RMSE concerns the frames, distinct from flight position error or each antenna phase centre.

### Page 7

**[p. 7](https://arxiv.org/pdf/2203.14471#page=7)    ·    Section 4.3.3, Eq. 4**  
Apply the measured vehicle-to-tag lever (−12,1,91) mm. The public visualizer uses (−12.45,1.27,90.8) mm. Test both in the same frames.

### Page 8

**[p. 8](https://arxiv.org/pdf/2203.14471#page=8)    ·    Table 3 and Section 4.3.4**  
The onboard sample clock can include transport time on the Vicon path. Test time alignment and CSV units.

**[p. 8](https://arxiv.org/pdf/2203.14471#page=8)    ·    Table 3, timestamp units**  
The printed label is ms. The public release CSV converter divides milliseconds by 1000 and labels s. Its Vicon intervals are about 0.005 in the file, consistent with 200 Hz when read in seconds.

**[p. 8](https://arxiv.org/pdf/2203.14471#page=8)    ·    Section 4.3.4**  
The moving metal cabinet can block two anchors. The human moving it also participates. No fabric result.

### Page 9

**[p. 9](https://arxiv.org/pdf/2203.14471#page=9)    ·    Section 6**  
Batch and ESKF comparisons use RMSE. A smaller average with future data cannot certify a real-time maximum.

### Page 10

**[p. 10](https://arxiv.org/pdf/2203.14471#page=10)    ·    Fig. 13 and Section 7.2**  
Report missing opportunities as well as the residuals of received differences.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py UTIL path/to/original.pdf
```

Local output  ·  `library/annotated/UTIL.pdf`  
SHA-256 of the original  ·  `6525c359d7bb71dadffe1d56d634814e5e2d1bcf2c81883cf5bc2567048b5674`  
[Locations and source hashes](../provenance/reading-index.json)
