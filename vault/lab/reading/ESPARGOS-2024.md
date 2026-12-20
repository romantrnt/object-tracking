*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Euchner & ten Brink. ESPARGOS: Phase-Coherent WiFi CSI Datasets for Wireless Sensing Research. arXiv:2408.16377v1 (2024).

[Source document](https://arxiv.org/pdf/2408.16377)    ·    4 pages    ·    7 highlights

Open author preprint, private study and local annotations. Dataset licensing is separate.

Check the hardware and coordinate assumptions underlying the 0007 passive measurement.

## Where the evidence applies

### Page 1

**[p. 1](https://arxiv.org/pdf/2408.16377#page=1)    ·    §I**  
A low-cost chip is one element of the array. A standalone device does not have this aperture.

### Page 2

**[p. 2](https://arxiv.org/pdf/2408.16377#page=2)    ·    §II, Fig. 2**  
Shared clock plus distributed phase reference permit array processing.

**[p. 2](https://arxiv.org/pdf/2408.16377#page=2)    ·    Fig. 2**  
Separate reference distribution is a hardware cost. A synchronized timestamp alone does not align carrier phase.

**[p. 2](https://arxiv.org/pdf/2408.16377#page=2)    ·    §III**  
Weight each complex coefficient with the amplitude factor from its own channel RSSI.

**[p. 2](https://arxiv.org/pdf/2408.16377#page=2)    ·    §III**  
Independent external tracking of a prism. Nominal instrument precision does not bound end-to-end timestamp error.

### Page 3

**[p. 3](https://arxiv.org/pdf/2408.16377#page=3)    ·    §III**  
Preserve the supplied array positions, axes and length units. There is no implicit transformation to the wall room.

**[p. 3](https://arxiv.org/pdf/2408.16377#page=3)    ·    Fig. 4**  
Example is a different dataset with a transmitting target. Do not copy its interpretation of pos into 0007.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py ESPARGOS-2024 path/to/original.pdf
```

Local output  ·  `library/annotated/ESPARGOS-2024.pdf`  
SHA-256 of the original  ·  `216a07a4c8f5d07fd17e1f9c8ce0c4d07ca8e553070c247dccaac299ad22e6d6`  
[Locations and source hashes](../provenance/reading-index.json)
