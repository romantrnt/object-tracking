*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# F. Wang, S. Zhou, S. Panev, J. Han and D. Huang. Person-in-WiFi: Fine-grained Person Perception using WiFi. ICCV 2019, pp. 5452–5461.

[Source document](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf)    ·    10 pages    ·    7 highlights

CVF Open Access proceedings. Link to the paper and preserve the original in the local library. No source frames are redistributed.

The physical array and the label generator determine what can be scored. Use the held-scene comparison to motivate a complete change of site and subject in the independent CSI test.

## Where the evidence applies

### Page 4

**[p. 4](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=4)    ·    §3.2, receiver**  
This test used a specific CSI extraction interface. Three antennas on a retail router do not establish access to equivalent channel samples.

**[p. 4](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=4)    ·    §4.1, Fig. 5**  
OpenPose provides joint and affinity fields. Mask R-CNN supplies person masks. Both label the camera plane.

### Page 6

**[p. 6](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=6)    ·    §5, Eq. 5**  
PCK uses a normalized pixel distance. The threshold cannot be interpreted in millimetres in a room.

**[p. 6](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=6)    ·    §5, first split**  
Early samples train the model. Later samples of the same people and settings score it. Compare the explicitly disjoint scenes separately.

### Page 7

**[p. 7](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=7)    ·    §5.4, Table 3**  
The independent image annotation check uses 160 frames from the test set. It has a different reference from the primary automatic labels.

### Page 8

**[p. 8](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=8)    ·    §5.5, Fig. 13**  
With 14 training and two test scenes, the adversarial alignment changes the held-scene mask score. The 16 configurations come from two kinds of space.

**[p. 8](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf#page=8)    ·    §5.5, new scenes**  
The smaller joint score concerns mPCK at 0.20 on unseen scenes. It gives no per-tool ownership, motion deadline or absolute tip.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Person-in-WiFi path/to/original.pdf
```

Local output  ·  `library/annotated/Person-in-WiFi.pdf`  
SHA-256 of the original  ·  `4bba5fe5e4b97618b3a37d1cb2dfa372d65d21618906f2290820691ec19764d8`  
[Locations and source hashes](../provenance/reading-index.json)
