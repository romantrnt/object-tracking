*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# M. Zhao et al. Through-Wall Human Pose Estimation Using Radio Signals. CVPR 2018. doi:10.1109/CVPR.2018.00768.

[Source document](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf)    ·    10 pages    ·    8 highlights

CVF Open Access proceedings. Link at source. Original imagery stays outside the research copy.

Examine what the receiver and deadline see. RF-Pose estimates image-plane skeletons with custom hardware, and its temporal context can include future observations.

## Where the evidence applies

### Page 3

**[p. 3](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=3)    ·    §3, Fig. 2**  
Horizontal and vertical arrays provide complex projections. The hardware is a frequency-swept instrument operating in a similar band to Wi-Fi.

**[p. 3](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=3)    ·    §3, resolution**  
Resolution is a property of the radio. Do not substitute it for inferred joint accuracy or a wall error bound.

### Page 5

**[p. 5](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=5)    ·    §4.3, input sequence**  
One hundred RF frames enter the encoder. Output frequency alone does not determine the age of information.

**[p. 5](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=5)    ·    §6.1, through-wall reference**  
The separate test rig reconstructs the human, then projects to the reference image. The score is in that view.

### Page 6

**[p. 6](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=6)    ·    Table 1, through-wall set**  
Average precision over OKS thresholds on 1,000 test examples through walls. OpenPose supervises training in visible settings.

### Page 7

**[p. 7](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=7)    ·    Fig. 7b**  
A metal obstacle or overlapping reflections can defeat this method. RF and optical failures need not be independent.

### Page 8

**[p. 8](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=8)    ·    §6.3, Fig. 10**  
Sensitivity extends to neighbouring frames in both directions. Recompute a causal system at its deadline before comparing to live output.

**[p. 8](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhao_Through-Wall_Human_Pose_CVPR_2018_paper.pdf#page=8)    ·    §7, scope**  
People can also shield the RF path. Separate a two-person demonstration from controlled two-device identity tests.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py RF-Pose path/to/original.pdf
```

Local output  ·  `library/annotated/RF-Pose.pdf`  
SHA-256 of the original  ·  `f139841c5665a810da311b892e677499d4a86ab826d517bcacdffb939b7cc208`  
[Locations and source hashes](../provenance/reading-index.json)
