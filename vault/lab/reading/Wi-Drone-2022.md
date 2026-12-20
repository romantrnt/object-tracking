*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# G. Chi, Z. Yang, J. Xu, C. Wu, J. Zhang, J. Liang and Y. Liu. Wi-Drone: Wi-Fi-based 6-DoF Tracking for Indoor Drone Flight Control. MobiSys 2022. DOI 10.1145/3498361.3538936.

[Source document](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf)    ·    13 pages    ·    14 highlights

Public author-hosted paper. Copyright ACM. Retain original and marked copy privately. Link the paper and use original claim notes in the public archive.

Instrumented active receiver. Separate a rank-deficient direction constraint at one instant from multi-antenna phase increments and a trajectory prior.

## Where the evidence applies

### Page 2

**[p. 2](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=2)    ·    §2.2 · common CSI**  
Section 2.2. Both terms originate from CSI packets. Two feature families do not establish independent errors.

### Page 4

**[p. 4](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=4)    ·    Eq. 5 · directions**  
Equation 5 uses a direction pair and range. A rotation about that line leaves the direction equation unchanged.

**[p. 4](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=4)    ·    Eq. 7 · rank**  
Equation 7. The cross-product matrix from a single vector pair has rank one. A chosen SVD completion cannot measure twist.

### Page 5

**[p. 5](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=5)    ·    Fig. 3 · motion**  
Figure 3. Relative motion comes from additional path directions and spatially separated phase centres.

### Page 6

**[p. 6](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=6)    ·    Eq. 16 · lever arms**  
Equations 15 to 17. Direction differences and known baselines determine local rank. Phase is cyclic.

### Page 7

**[p. 7](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=7)    ·    Eq. 20 · pose likelihood**  
Equation 20 gives a convenient direct-path forward model. Equation 24 also uses the prior and phase term.

**[p. 7](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=7)    ·    §5.3 · global optimization**  
Retrospective global adjustment is distinct from an instant control output.

### Page 8

**[p. 8](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=8)    ·    Fig. 7 · receiver**  
Figure 7. Four AR9580 cards. The radio electronics are on the tracked object.

**[p. 8](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=8)    ·    §6.2 · calibration**  
Calibration of RF-chain phase and nonlinearity precedes angle estimation.

### Page 9

**[p. 9](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=9)    ·    §7.1 · reference**  
OptiTrack reference, controlled flights over 5 to 30 m. The paper calls the error an average.

**[p. 9](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=9)    ·    §7.2 · error**  
Section 7.2.1 reports mean location error and 3.8 degrees rotation. The 2.1 degree number on the next page is azimuth only.

### Page 11

**[p. 11](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=11)    ·    Fig. 13c · one AP**  
Section 7.3.3. Their one AP result includes their entire method. It does not isolate the direct ray.

**[p. 11](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=11)    ·    Fig. 16 · latency**  
Figure 16. End-to-end mean. Distinguish packet cadence, control output and tail latency.

### Page 12

**[p. 12](https://tns.thss.tsinghua.edu.cn/widar3.0/data/Wi-Drone_paper.pdf#page=12)    ·    §8 · NLOS**  
Section 8 identifies a remaining limitation under prolonged blockage.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Wi-Drone-2022 path/to/original.pdf
```

Local output  ·  `library/annotated/Wi-Drone-2022.pdf`  
SHA-256 of the original  ·  `1fa908900c65bab958406de73617df42dbb98cad584ce71785e66105d357fe76`  
[Locations and source hashes](../provenance/reading-index.json)
