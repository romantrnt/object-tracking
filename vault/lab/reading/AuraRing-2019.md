*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Salemi Parizi, Whitmire & Patel. AuraRing. Proc. ACM IMWUT 3(4), article 150, 2019. DOI 10.1145/3369831

[Source document](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf)    ·    28 pages    ·    10 highlights

University of Washington authors’ PDF for individual study under the p. 1 notice. Keep copyright and citation intact. No public copy.

Distinguish a single magnetic axis from a 6D pose. Test reach, direction sign and dependence on an external wrist reference.

## Where the evidence applies

### Page 5

**[p. 5](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=5)    ·    §3, magnetic axis**  
The transmitter supplies one axis. A rotation around it leaves the centred dipole field unchanged. Test the actual tool alignment.

### Page 10

**[p. 10](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=10)    ·    §4.2, Fig. 6**  
Rectification loses the channel sign. Finger constraints limit possible directions. A free handheld tool can reverse.

### Page 12

**[p. 12](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=12)    ·    §5.1, Eqs. 4–5**  
A 472 Hz sensor stream and optical data were aligned offline. Dropped optical frames cannot measure performance during reference loss.

### Page 16

**[p. 16](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=16)    ·    §7.1.1, Fig. 10**  
The observed distances are much shorter than the 46–61 cm in the optional block experiment. Avoid transferring noise parameters.

**[p. 16](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=16)    ·    §7.1.1, Table 1**  
Twelve of fourteen participants remained after reference occlusions. Table 1 reports means over retained data.

### Page 17

**[p. 17](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=17)    ·    §7.1.2, Figs. 11–12**  
The iterative means of 4.41 mm and 4.65 degrees refer to position and direction in the wrist frame. Axial roll is absent.

### Page 20

**[p. 20](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=20)    ·    §7.2, Fig. 17**  
One voltage channel responded to a staged displacement. The resolution experiment does not determine 3D accuracy.

### Page 22

**[p. 22](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=22)    ·    §8.2, Fig. 19**  
The plotted global handwriting examples use an optical wrist reference. Relative handwriting can also be recorded locally.

### Page 24

**[p. 24](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=24)    ·    §9, session calibration**  
A per-session calibration change accompanies the 1.5 mm result. Keep this separate from the cross-user error.

**[p. 24](https://ubicomplab.cs.washington.edu/pdfs/auraring.pdf#page=24)    ·    §9, range**  
This is detection of field changes. No pose accuracy at this range is reported.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py AuraRing-2019 path/to/original.pdf
```

Local output  ·  `library/annotated/AuraRing-2019.pdf`  
SHA-256 of the original  ·  `01c0c4150810d1061f430e3fc945a1d511f79067566fbc9dbaca8c000b387139`  
[Locations and source hashes](../provenance/reading-index.json)
