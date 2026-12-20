*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# F. Landis Markley. Attitude Determination Using Two Vector Measurements. NASA Goddard, NTRS 19990052720 (1999).

[Source document](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf)    ·    14 pages    ·    7 highlights

NASA NTRS marks this as a US Government work, public use permitted. This copy is an OCR scan. Inspect the page images for mathematical symbols.

Analytic ambiguity of a single direction, sensitivity of a second direction and correct weighting under unequal precision.

## Where the evidence applies

### Page 1

**[p. 1](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=1)    ·    Introduction · unmeasured twist**  
A unit vector has two degrees of freedom. Twisting around the matched axis does not change its image.

### Page 2

**[p. 2](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=2)    ·    Eq. 5 · degeneracy**  
Equations 5a and 5b. The normal fails to exist for a parallel or antiparallel pair.

### Page 3

**[p. 3](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=3)    ·    Eq. 15 · least squares**  
Equation 15. Proper-rotation least squares. The paper transforms reference to body. Our R is its transpose.

### Page 4

**[p. 4](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=4)    ·    Eq. 26 · uniqueness**  
When the second singular value vanishes, the optimizing rotation is not unique.

### Page 5

**[p. 5](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=5)    ·    Eq. 43 · rotation convention**  
The sign convention for quaternion multiplication matters when porting formulas.

### Page 11

**[p. 11](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=11)    ·    Table 2 · reference frame**  
The timing comparison reports an oracle choice of reference frame. Reuse the mathematics without transplanting the benchmark.

### Page 12

**[p. 12](https://ntrs.nasa.gov/api/citations/19990052720/downloads/19990052720.pdf#page=12)    ·    Table 3 · unequal weights**  
Table 3. Highly unequal directional accuracy changes the preferred estimator. Use inverse per-axis variance with known independent errors.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Markley-1999 path/to/original.pdf
```

Local output  ·  `library/annotated/Markley-1999.pdf`  
SHA-256 of the original  ·  `b1bd4b6367c0bca8915c8032216054cd36f9d732c6d95d9bd50803408ef73d29`  
[Locations and source hashes](../provenance/reading-index.json)
