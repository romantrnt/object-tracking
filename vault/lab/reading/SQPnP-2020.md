*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# G. Terzakis and M. Lourakis. A Consistently Fast and Globally Optimal Solution to the Perspective-n-Point Problem. ECCV 2020, ECVA open proceedings.

[Source document](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf)    ·    17 pages    ·    7 highlights

Public conference copy. Private marked reading copy only. Cite the proceedings.

Monocular cold start and fallback on four synthetic LED centroids. Evaluate the metric tip and the wall separately from reprojection.

## Where the evidence applies

### Page 2

**[p. 2](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=2)    ·    Fig. 1 and §1**  
A bearing is connected to a known 3D landmark. Swapped labels violate this assumption.

### Page 5

**[p. 5](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=5)    ·    Eq. 2**  
The squared cost is depth weighted in the calibrated coordinates. Benchmark pixel RMS and physical tip error separately.

### Page 10

**[p. 10](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=10)    ·    §2.2 and Eq. 13**  
Two nearby starts are an empirical algorithmic choice. The library variant is used as implemented.

**[p. 10](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=10)    ·    §2.3**  
Check every observed marker for positive depth. Small patterns have additional ambiguities.

### Page 12

**[p. 12](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=12)    ·    §4.1**  
Point SD 3 m, focal length 1400 px, noise variance 2–17 px² and 4–10 points. A slender handheld pattern has different conditioning.

### Page 13

**[p. 13](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=13)    ·    Fig. 3**  
The comparison concerns image error. Measure tip and wall directly rather than infer either from this curve.

### Page 14

**[p. 14](https://www.ecva.net/papers/eccv_2020/papers_ECCV/papers/123460460.pdf#page=14)    ·    §4.1 Results and Table 1**  
The preceding reference is a maximum-likelihood reprojection fit initialized at truth. The metric does not imply submillimetre coordinates.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py SQPnP-2020 path/to/original.pdf
```

Local output  ·  `library/annotated/SQPnP-2020.pdf`  
SHA-256 of the original  ·  `34d36687e6744d7223a4da9802681b95cde946ee2b6b6b53162948531e70f20a`  
[Locations and source hashes](../provenance/reading-index.json)
