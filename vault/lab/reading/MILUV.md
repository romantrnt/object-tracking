*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# M. A. Shalaby et al. MILUV: A Multi-UAV Indoor Localization dataset with UWB and Vision. arXiv:2504.14376v1, April 2025.

[Source document](https://arxiv.org/pdf/2504.14376)    ·    18 pages    ·    8 highlights

Author preprint via arXiv. Reading copy only. Figshare+ data released separately under CC BY 4.0.

Inspect simultaneous tag identity, transaction duplication, interval distributions and calibration on three multi-vehicle records. No handheld or cloth benchmark.

## Where the evidence applies

### Page 4

**[p. 4](https://arxiv.org/pdf/2504.14376#page=4)    ·    §4.1, flight arena**  
The observed volume is about 4 × 4 × 3 m. No room-scale performance transfer.

### Page 6

**[p. 6](https://arxiv.org/pdf/2504.14376#page=6)    ·    §5.2.3, access control and Fig. 7**  
The schedule selects a pair. Both endpoints and passive listeners can log the same transaction.

### Page 7

**[p. 7](https://arxiv.org/pdf/2504.14376#page=7)    ·    §5.2.4, recording overhead**  
CIR collection and obstruction change together in one comparison. Do not attribute the change in gaps to an occluder alone.

### Page 8

**[p. 8](https://arxiv.org/pdf/2504.14376#page=8)    ·    §6.1, reference-derived bias**  
Exclude generated bias curves from the online input. Keep reference-based correction out of a deployed estimator.

### Page 10

**[p. 10](https://arxiv.org/pdf/2504.14376#page=10)    ·    §6.4, two clock domains**  
The network synchronizes host clocks. No ground truth for all device clocks is supplied.

### Page 12

**[p. 12](https://arxiv.org/pdf/2504.14376#page=12)    ·    Table 6, three-vehicle configuration**  
Check the actual initiating identifiers and the development kit. The column is inconsistent with the one-tag record.

### Page 13

**[p. 13](https://arxiv.org/pdf/2504.14376#page=13)    ·    Table 8, UWB range fields**  
Use directed endpoints and raw timestamps to identify exchanges. A logging folder alone does not identify the initiator.

### Page 16

**[p. 16](https://arxiv.org/pdf/2504.14376#page=16)    ·    §10, limitations**  
Static obstacle results cannot validate dynamic soft occlusion.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py MILUV path/to/original.pdf
```

Local output  ·  `library/annotated/MILUV.pdf`  
SHA-256 of the original  ·  `308533b41034bc57688844813a2da1ca3f76b313f817c850cc5455231ca79e06`  
[Locations and source hashes](../provenance/reading-index.json)
