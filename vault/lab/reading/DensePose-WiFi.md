*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# J. Geng, D. Huang and F. De la Torre. DensePose From WiFi. arXiv:2301.00250v1.

[Source document](https://arxiv.org/pdf/2301.00250)    ·    13 pages    ·    9 highlights

Author preprint via arXiv. Local annotations refer to v1. The illustrations and source recordings stay with the authors.

Keep dense human surface correspondence separate from metric pose. Compare the protocol text with the earlier collection and use only values that can be reconciled across tables.

## Where the evidence applies

### Page 2

**[p. 2](https://arxiv.org/pdf/2301.00250#page=2)    ·    §2, representation**  
The surface coordinates parameterize a human body. They do not specify a tip in a room frame.

### Page 3

**[p. 3](https://arxiv.org/pdf/2301.00250#page=3)    ·    §3, Fig. 2**  
Nine antenna links at 30 frequencies and five times are supplied as magnitude and phase. This requires CSI access and synchronization.

### Page 6

**[p. 6](https://arxiv.org/pdf/2301.00250#page=6)    ·    §4.1, data lineage**  
The authors reuse the data described in reference 31. Counting the two publications as independent sensor collections would overstate replication.

**[p. 6](https://arxiv.org/pdf/2301.00250#page=6)    ·    §4.1, Fig. 7**  
Image models generate the reference. Dense correspondence scores measure agreement conditioned on those labels.

### Page 7

**[p. 7](https://arxiv.org/pdf/2301.00250#page=7)    ·    §4.2, same layout**  
This split is described as random. The cited predecessor uses the first 80% per group. These are different held-time assumptions.

**[p. 7](https://arxiv.org/pdf/2301.00250#page=7)    ·    §4.2, different layout**  
The held configuration is a classroom layout, one of sixteen. Generalization to a new building or hardware is unmeasured here.

### Page 8

**[p. 8](https://arxiv.org/pdf/2301.00250#page=8)    ·    §4.7, Tables 2, 6 and 8**  
Use ordinary dpAP with GPS, which agrees in the same-layout summaries. Masked GPS and some threshold-specific entries disagree across tables.

### Page 9

**[p. 9](https://arxiv.org/pdf/2301.00250#page=9)    ·    §4.7, different layout**  
The final WiFi model scores 25.4, the baseline 22.3 and the image model 60.2 on the same ordinary dpAP metric.

### Page 10

**[p. 10](https://arxiv.org/pdf/2301.00250#page=10)    ·    Fig. 8**  
Crowding is a documented failure case. A person mask alone cannot authenticate either device during a crossing.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py DensePose-WiFi path/to/original.pdf
```

Local output  ·  `library/annotated/DensePose-WiFi.pdf`  
SHA-256 of the original  ·  `79e410d611cf1fce59906fb6029e819c60c9ad628363ca5b29efc9728ff69195`  
[Locations and source hashes](../provenance/reading-index.json)
