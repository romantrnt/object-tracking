*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Strohmayer & Kampel. Directional Antenna Systems for Long-Range Through-Wall Human Activity Recognition. arXiv:2401.01388v1, 2024. ICIP 2024, DOI 10.1109/ICIP51287.2024.10647666.

[Source document](https://arxiv.org/pdf/2401.01388)    ·    6 pages    ·    8 highlights

Public author preprint on arXiv. Personal reading and annotations, no public PDF copy. Data record 10.5281/zenodo.13950918 has its own CC BY 4.0 terms.

Separate device-free motion from instrumented position. Hold out antenna, path and activity zones. Count false alarms on recorded empty intervals.

## Where the evidence applies

### Page 2

**[p. 2](https://arxiv.org/pdf/2401.01388#page=2)    ·    §III.A, hardware**  
Nominal transmission interval is 10 ms. Use receiver timestamps to check jitter and gaps. Both ends are ESP32-S3.

### Page 3

**[p. 3](https://arxiv.org/pdf/2401.01388#page=3)    ·    §III.B, Fig. 3**  
A single office with two placement scenarios. The five zones represent places within this setting. There is no independent building trial.

### Page 4

**[p. 4](https://arxiv.org/pdf/2401.01388#page=4)    ·    §III.D, Table I**  
PIFA in these files includes a reflector. A change of antenna is a hardware change within one chip family.

**[p. 4](https://arxiv.org/pdf/2401.01388#page=4)    ·    §III.D**  
The stated duration must be checked against the packet files. Empty is a separate recording. A stationary person was not labelled.

**[p. 4](https://arxiv.org/pdf/2401.01388#page=4)    ·    §III.D, Fig. 5**  
The original transform groups packets after trimming and filtering. Re-index our non-overlapping windows by seconds to account for packet loss.

### Page 5

**[p. 5](https://arxiv.org/pdf/2401.01388#page=5)    ·    §III.D**  
The third class includes walking. Do not interpret it as an isolated brush stroke or an optical obstruction.

**[p. 5](https://arxiv.org/pdf/2401.01388#page=5)    ·    §IV.A, Table II**  
The baseline splits each condition. Across-antenna and across-path predictions are different tests. Do not compare their headline scores as the same metric.

### Page 6

**[p. 6](https://arxiv.org/pdf/2401.01388#page=6)    ·    §IV.B**  
Within-condition NLOS performance favours the biquad. The evidence does not establish which source transfers better.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Directional-2024 path/to/original.pdf
```

Local output  ·  `library/annotated/Directional-2024.pdf`  
SHA-256 of the original  ·  `acead90a5b6237598fc06f367ec0e0d8897682a9880e8e5f485f7122a00354d8`  
[Locations and source hashes](../provenance/reading-index.json)
