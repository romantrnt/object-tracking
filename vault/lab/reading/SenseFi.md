*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# J. Yang et al. SenseFi: A Library and Benchmark on Deep-Learning-Empowered WiFi Human Sensing. arXiv:2207.07859v3. Published in Patterns, 2023.

[Source document](https://arxiv.org/pdf/2207.07859)    ·    15 pages    ·    7 highlights

Author preprint via arXiv. The article and code release have separate terms. The reading notes refer to v3, the benchmark repository identifies MIT-licensed code.

A benchmark of recognition models, split choices and input representations. Use its classifications as a design reference. Evaluate generalization on the same clips and held groups instead of importing a leaderboard value.

## Where the evidence applies

### Page 3

**[p. 3](https://arxiv.org/pdf/2207.07859#page=3)    ·    §II-C, representation**  
Widar uses processed motion profiles. A direct comparison with raw ESP amplitudes would conflate platform, preprocessing and task.

### Page 8

**[p. 8](https://arxiv.org/pdf/2207.07859#page=8)    ·    §V-A, segmentation**  
UT-HAR comes from one environment and overlapped windows. Nearby test data can share content with training data.

**[p. 8](https://arxiv.org/pdf/2207.07859#page=8)    ·    §V-B, partition**  
The text specifies stratified sampling. The counts in Table II do not all follow that ratio. Holding out an entire site and person is a different experiment.

### Page 9

**[p. 9](https://arxiv.org/pdf/2207.07859#page=9)    ·    Table II, platforms**  
Intel and Atheros, raw amplitudes and a motion representation. Input durations and output classes differ.

**[p. 9](https://arxiv.org/pdf/2207.07859#page=9)    ·    Table III, Widar**  
The table and p. 11 text differ on the ResNet-18 result. Preserve this as an unresolved discrepancy rather than transferring the number.

### Page 10

**[p. 10](https://arxiv.org/pdf/2207.07859#page=10)    ·    §V-E, transfer**  
Features are reused across tasks on one platform. This is distinct from transferring one action taxonomy to an unseen room.

### Page 11

**[p. 11](https://arxiv.org/pdf/2207.07859#page=11)    ·    §V-F, Fig. 9**  
This value conflicts with Table III of the same preprint. The discussion alone cannot support a model ranking.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py SenseFi path/to/original.pdf
```

Local output  ·  `library/annotated/SenseFi.pdf`  
SHA-256 of the original  ·  `631a6a8401b090e1e18738b24bdfbd15726aad3d022326da781dc3febf8b5377`  
[Locations and source hashes](../provenance/reading-index.json)
