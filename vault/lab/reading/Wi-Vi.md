*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# F. Adib and D. Katabi. See Through Walls with Wi-Fi! ACM SIGCOMM 2013.

[Source document](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf)    ·    12 pages    ·    6 highlights

Author-hosted paper. Personal reading copy with publication notice preserved. The public record links to the original.

Separate a purpose-built OFDM sensor from the CSI available through a network interface. Distinguish counting movement over a long trial from assigning current handheld poses.

## Where the evidence applies

### Page 4

**[p. 4](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=4)    ·    §4.1, static background**  
Static reflectors are suppressed. A stationary person and an empty room require different tests from a movement counter.

### Page 5

**[p. 5](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=5)    ·    §5.1, Fig. 3**  
The emulated spatial sampling depends on motion. A sign of approach or recession is a weaker output than room coordinates.

### Page 8

**[p. 8](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=8)    ·    §7.1, instruments**  
Three software radios with directional antennas and a common clock. This is a custom OFDM platform.

**[p. 8](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=8)    ·    §7.1, implemented bandwidth**  
Although the introduction discusses a 20 MHz channel, the real-time prototype reduced the transmitted bandwidth to 5 MHz. Post-processing was offline.

### Page 9

**[p. 9](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=9)    ·    §7.4, moving subjects**  
Eighty balanced trials cover zero to three movers. Excluding the initial calibration, each count uses a whole trial.

### Page 10

**[p. 10](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf#page=10)    ·    §7.4, Table 2**  
The two-person count is correct on 17 of 20 trials across the two room directions. Counting two movers supplies no stable object labels.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Wi-Vi path/to/original.pdf
```

Local output  ·  `library/annotated/Wi-Vi.pdf`  
SHA-256 of the original  ·  `8d099738c6d6d28f436949737631f785ba8a2a98fbfb45e2381a9a6f736cfbdd`  
[Locations and source hashes](../provenance/reading-index.json)
