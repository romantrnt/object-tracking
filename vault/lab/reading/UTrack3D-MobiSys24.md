*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Cao, Dhekne & Ammar. UTrack3D. MobiSys 2024, pp. 345–358. DOI 10.1145/3643832.3661881

[Source document](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf)    ·    14 pages    ·    12 highlights

Georgia Tech author PDF. CC BY-NC 4.0 notice on p. 1. Personal annotated copy only. Separate Zenodo data licence.

Compare relative path accuracy with absolute coordinates, test phase cycle continuity and audit the three released data examples.

## Where the evidence applies

### Page 1

**[p. 1](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=1)    ·    Abstract, Fig. 1**  
The tested volume is 1.5 × 0.8 × 0.8 m. The paper evaluates a single phase centre.

### Page 4

**[p. 4](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=4)    ·    §3, Eqs. 3–4**  
The phase on one receiver is differenced across antennas, then across time. Short sampling intervals keep increments on one branch.

### Page 5

**[p. 5](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=5)    ·    Fig. 5, §4.2**  
After peak candidates are exhausted, a motion prediction can replace a direct observation. A returned point need not be a fresh measurement.

### Page 7

**[p. 7](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=7)    ·    §4.3.2, location solver**  
The sufficient speed ceiling λR/4 presumes two consecutive useful packets. Divide by the actual number of intervals across a gap.

### Page 8

**[p. 8](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=8)    ·    §6.1, Figs. 12–13**  
The comparison permits spatial alignment. The ~9 mm P90 is given for two examples. Check alignment, timing and sample selection against the code.

**[p. 8](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=8)    ·    §6.1, Fig. 13**  
Uncorrected intermediate outliers can propagate into later estimates. Test return jumps across a lost phase cycle.

### Page 9

**[p. 9](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=9)    ·    §6.2.2, Fig. 15**  
The heat maps use simulated 4 degree phase errors and clip errors at 50 mm. They do not establish an observed room maximum.

### Page 10

**[p. 10](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=10)    ·    §6.2.4, Figs. 18–19**  
A selected spot and the same recording with receiver subsets. The reported worst error with five receivers was still 28 mm.

### Page 11

**[p. 11](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=11)    ·    §6.2.6, Fig. 21**  
The listed PRE/JIT medians and the stated ordering conflict. Do not rank them from that sentence. The TWR median here is about 96 mm.

**[p. 11](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=11)    ·    §6.2.6, Fig. 22**  
Re-alignment removes a component of the initial error. A causal absolute tracker must retain it or estimate it from an independent reference.

**[p. 11](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=11)    ·    §6.2.7, Table 3**  
Body blocking can leave a CIR but lose the track. Metal can remove the CIR. Acrylic and wood measurements are separate from a moving fabric test.

### Page 12

**[p. 12](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf#page=12)    ·    §7, Absolute localization**  
The reported trajectory precision applies to relative motion. Budget room registration and the tag-to-tip lever separately.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py UTrack3D-MobiSys24 path/to/original.pdf
```

Local output  ·  `library/annotated/UTrack3D-MobiSys24.pdf`  
SHA-256 of the original  ·  `b46c94168d8ebe881c9c973de7723f60894c4f6c7e3dce2bae3b7755d41ebf3d`  
[Locations and source hashes](../provenance/reading-index.json)
