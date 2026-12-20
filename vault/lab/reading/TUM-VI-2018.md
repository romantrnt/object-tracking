*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# D. Schubert, T. Goll, N. Demmel, V. Usenko, J. Stückler and D. Cremers. The TUM VI Benchmark for Evaluating Visual-Inertial Odometry. IROS 2018, arXiv:1804.06120v3.

[Source document](https://arxiv.org/pdf/1804.06120)    ·    9 pages    ·    10 highlights

Public author preprint. Local reading copy with annotations. The separate TUM VI dataset is CC BY 4.0.

Independent stereo consistency checks, hand-eye and timestamp conventions, interpretation of calibrated rather than raw inertial data.

## Where the evidence applies

### Page 2

**[p. 2](https://arxiv.org/pdf/1804.06120#page=2)    ·    Table I · reference quality**  
The static marker figure does not bound the dynamic pose of an object, the tip lever arm or a wall hit.

### Page 3

**[p. 3](https://arxiv.org/pdf/1804.06120#page=3)    ·    III · external reference**  
This is a moving stereo rig looking at a fixed target. Its relative transform can challenge the image model.

**[p. 3](https://arxiv.org/pdf/1804.06120#page=3)    ·    III B · stereo exposure**  
Use equal capture timestamps for both lenses. The centre of an exposure is distinct from the time of delivery.

**[p. 3](https://arxiv.org/pdf/1804.06120#page=3)    ·    III C · inertial time**  
The published offset was already applied. A second correction would introduce a new error.

### Page 4

**[p. 4](https://arxiv.org/pdf/1804.06120#page=4)    ·    IV B and Fig. 4 · time registration**  
A gyroscope and rotational reference qualify a time offset independently of acceleration magnitude.

### Page 5

**[p. 5](https://arxiv.org/pdf/1804.06120#page=5)    ·    IV D · Eq. 5**  
The linear data still carry exposure and vignette effects. Converting to eight bits for tag detection changes the image.

### Page 6

**[p. 6](https://arxiv.org/pdf/1804.06120#page=6)    ·    Fig. 5 · Allan fits**  
Read the stated fitting windows and excluded gyro axis before transporting this noise model.

**[p. 6](https://arxiv.org/pdf/1804.06120#page=6)    ·    V B · format**  
We process the 512 × 512 export. Greater pixel density would be a separate experiment.

### Page 7

**[p. 7](https://arxiv.org/pdf/1804.06120#page=7)    ·    Fig. 6 · estimator timing**  
Synchronous evaluation of a trajectory does not establish that its computation met each deadline.

**[p. 7](https://arxiv.org/pdf/1804.06120#page=7)    ·    VI A · Eq. 6**  
An aligned trajectory score can hide absolute registration error. Preserve raw room coordinates for the wall task.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py TUM-VI-2018 path/to/original.pdf
```

Local output  ·  `library/annotated/TUM-VI-2018.pdf`  
SHA-256 of the original  ·  `aba8e5054e8caeac0505372e832df35851f4ef0790d97bca270204c93ba0c6b6`  
[Locations and source hashes](../provenance/reading-index.json)
