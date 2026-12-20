*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# J. Wang and E. Olson. AprilTag 2: Efficient and robust fiducial detection. IROS 2016, doi:10.1109/IROS.2016.7759617.

[Source document](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf)    ·    6 pages    ·    6 highlights

Author-hosted paper, retained as a private reading copy. The AprilTag 3.4.5 detector used here has a separate BSD-2-Clause license.

Distinguish payload, quad generation, decimation, edge localization and measured marker size. Test both a full frame and decimation on identical images.

## Where the evidence applies

### Page 2

**[p. 2](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=2)    ·    §III-A, tradeoff**  
A detector that prizes speed and specificity can lose a partly hidden border. Suppression and label substitution must be scored separately.

### Page 3

**[p. 3](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=3)    ·    §III-C, nearby borders**  
Codes must first yield separable quadrilaterals. Count independent body tracks during image overlap.

### Page 4

**[p. 4](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=4)    ·    Table I, negatives**  
The false positive denominator is a large set of natural images. The small noise-only control in this lab has a different scene distribution.

### Page 5

**[p. 5](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=5)    ·    §IV-B, figures 5–7**  
The synthetic pose study varies distance and off-axis angle separately. Inspect identity, translation and wall error on the same moving frames.

**[p. 5](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=5)    ·    Figure 8, physical target**  
The rectified 1296 × 964 camera observed a mosaic of 167 mm markers. A 60 mm moving patch cannot inherit the 7 m result.

### Page 6

**[p. 6](https://april.eecs.umich.edu/pdfs/wang2016iros.pdf#page=6)    ·    §IV-C, computation**  
Use local service measurements on the actual images. The paper's absolute timings depend on both the processor and quad count.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py AprilTag-2 path/to/original.pdf
```

Local output  ·  `library/annotated/AprilTag-2.pdf`  
SHA-256 of the original  ·  `67b9c4b288f497e77f0cf096de9ee2676b14de7872f72d6405b87d0fe3941080`  
[Locations and source hashes](../provenance/reading-index.json)
