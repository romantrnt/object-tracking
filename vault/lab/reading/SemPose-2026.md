*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Nguyen, Gian and Nguyen. SemPose-Fi. arXiv:2612.22460v1, 14 Dec 2026.

[Source document](https://arxiv.org/pdf/2612.22460v1)    ·    10 pages    ·    10 highlights

Public author preprint. Local reading and annotations only. The accompanying implementation uses MIT terms. No MM-Fi participant data or weights used.

Distinguish test-site adaptation, alignment and human keypoints from rigid point and wall accuracy. Compare inference costs with capture-to-display requirements.

## Where the evidence applies

### Page 3

**[p. 3](https://arxiv.org/pdf/2612.22460v1#page=3)    ·    Fig. 2 and III.A**  
The deployment message contains semantic codes derived from calibrated phase and amplitude. No independent line-of-sight flag is described.

### Page 5

**[p. 5](https://arxiv.org/pdf/2612.22460v1#page=5)    ·    IV.B, Eq. 13**  
This bounds codebook lag under assumed drift. It does not bound a room-frame tool error.

### Page 6

**[p. 6](https://arxiv.org/pdf/2612.22460v1#page=6)    ·    VI.A, metrics**  
PCK@50 uses half a torso distance. It must never be relabelled 50 mm.

**[p. 6](https://arxiv.org/pdf/2612.22460v1#page=6)    ·    VI.A, protocol**  
The target site contributes signals for adaptation. Compare source-only, target adaptation and the disjoint-subject check separately.

**[p. 6](https://arxiv.org/pdf/2612.22460v1#page=6)    ·    VI.A, fairness**  
The paper also gives a separate unseen-subject comparison, 335.3 to 285.7 mm.

### Page 7

**[p. 7](https://arxiv.org/pdf/2612.22460v1#page=7)    ·    VI.B, Table I**  
Similarity alignment changes the question. Three-seed adapted P1 MPJPE is 266.4 mm, a skeletal average.

**[p. 7](https://arxiv.org/pdf/2612.22460v1#page=7)    ·    VI.B, Table II**  
Mean across the four target scenes is 225.0 mm. E04 has the largest adaptation gain.

### Page 8

**[p. 8](https://arxiv.org/pdf/2612.22460v1#page=8)    ·    VI.B, communication**  
An informative prior can still produce plausible poses when the message carries no useful information. Verify with an ablation.

### Page 9

**[p. 9](https://arxiv.org/pdf/2612.22460v1#page=9)    ·    VI.E, Table V**  
Offline adaptation consumes target recordings in addition to the reported local inference runtime.

**[p. 9](https://arxiv.org/pdf/2612.22460v1#page=9)    ·    Fig. 6 and Table VI**  
A 24.6 km network path tests message transfer. It is not a sensing distance. End-to-end here refers to edge compute and RTT.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py SemPose-2026 path/to/original.pdf
```

Local output  ·  `library/annotated/SemPose-2026.pdf`  
SHA-256 of the original  ·  `80a8cdcbdc9f44fb938c944748cb962a4afdc7ba9b6a0756bff70e7d74e1e3ca`  
[Locations and source hashes](../provenance/reading-index.json)
