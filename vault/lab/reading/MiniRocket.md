*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# A. Dempster, D. F. Schmidt and G. I. Webb. MiniRocket: A Very Fast (Almost) Deterministic Transform for Time Series Classification. KDD 2021. doi:10.1145/3447548.3467231.

[Source document](https://arxiv.org/pdf/2012.08791)    ·    10 pages    ·    7 highlights

Author version, arXiv:2012.08791v2. The first page permits personal reading and rules out redistribution. Retain only the reference and annotation coordinates in the portable lab.

Test whether the dependence on a familiar room survives a stronger temporal classifier. Use the multivariate implementation in aeon, with independent fits, instead of interpreting published UCR scores as Wi-Fi accuracy.

## Where the evidence applies

### Page 3

**[p. 3](https://arxiv.org/pdf/2012.08791#page=3)    ·    §3.1.1, kernels**  
The basis uses fixed short filters with different dilations. These series are amplitudes indexed by packet.

### Page 4

**[p. 4](https://arxiv.org/pdf/2012.08791#page=4)    ·    §3.1.3, bias**  
Fit the transform separately in each training fold. Reusing the entire archive to choose thresholds could leak information from the held room.

**[p. 4](https://arxiv.org/pdf/2012.08791#page=4)    ·    §3.1.5, boundaries**  
Separate real repeated receiver rows from numerical padding internal to the transform. Constant offsets can affect zero-padded boundary locations.

**[p. 4](https://arxiv.org/pdf/2012.08791#page=4)    ·    §3.1.6, number of features**  
A request for 10,000 produces 9,996. The code checks the exact width.

### Page 6

**[p. 6](https://arxiv.org/pdf/2012.08791#page=6)    ·    §3.3, readout**  
Use a linear readout. Each training set is smaller than the number of transformed features.

**[p. 6](https://arxiv.org/pdf/2012.08791#page=6)    ·    §4.1, Fig. 4**  
The reported archive is a different task. Re-evaluate with disjoint person and site groups on recorded data.

### Page 8

**[p. 8](https://arxiv.org/pdf/2012.08791#page=8)    ·    Conclusion**  
Channel subsets introduce additional variation in the multivariate implementation. Pin the package, thread count and transform seed.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py MiniRocket path/to/original.pdf
```

Local output  ·  `library/annotated/MiniRocket.pdf`  
SHA-256 of the original  ·  `9eedb99f33acdf5c0ffd400004f029e158101ef0115cc4dec7cd5e975db9bad8`  
[Locations and source hashes](../provenance/reading-index.json)
