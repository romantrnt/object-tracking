*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Jiang, Dellaert & Dhekne, ObjectTrack: 6DoF Object Tracking Through UWB-IMU Fusion, IPIN 2025. IEEE 11213306.

[Source document](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf)    ·    6 pages    ·    8 highlights

Public author-hosted manuscript. No redistribution licence assumed. Keep the working copy private.

Contrast the online and post-processed distributions. The reference region and tracking conditions set different bounds from the room dimensions.

## Where the evidence applies

### Page 1

**[p. 1](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=1)    ·    Abstract, cf. p. 5**  
The prominent orientation statement belongs to this prototype. The text does not establish the same percentile for every real-time run.

**[p. 1](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=1)    ·    Section I**  
A room with eight anchors surrounds a smaller volume in which OptiTrack provides a reference.

### Page 3

**[p. 3](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=3)    ·    Section III B, Eq. 4**  
The reported roughly 10 ms concerns optimization. Retain measurement scheduling, packet transport and display separately.

### Page 4

**[p. 4](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=4)    ·    Section III C, Eq. 6**  
This robustification is described for calibration. It does not validate a particular online NLOS gate.

**[p. 4](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=4)    ·    Section V, Fig. 6**  
An approximately 4 by 4 m reference volume inside the larger room.

### Page 5

**[p. 5](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=5)    ·    Section V A1, Fig. 7a**  
The below-10 cm position P90 is a best estimate with post-processing for most activities.

**[p. 5](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=5)    ·    Section V A2, Fig. 7b**  
Without future samples the authors report 12 to 17 cm P90 absolute position error.

### Page 6

**[p. 6](https://faculty.cc.gatech.edu/~dhekne/ObjectTrack_IPIN2025.pdf#page=6)    ·    Fig. 9**  
The reference itself can lose confidence. Exclude or separately report those intervals.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py ObjectTrack-IPIN25 path/to/original.pdf
```

Local output  ·  `library/annotated/ObjectTrack-IPIN25.pdf`  
SHA-256 of the original  ·  `f024adf804510177efdc4e37a853d5b9b5f21fd89551bd1a581a77e28f788fa4`  
[Locations and source hashes](../provenance/reading-index.json)
