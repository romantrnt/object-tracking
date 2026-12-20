*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# J. M. Fitzpatrick, J. B. West and C. R. Maurer Jr. Predicting Error in Rigid-body, Point-based Registration. Revised manuscript for IEEE TMI, 1998. DOI 10.1109/42.736021.

[Source document](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf)    ·    16 pages    ·    7 highlights

Public RIRE project manuscript. Page references include its title page. No redistribution assumed. The original Type 3 glyphs have no usable text mapping. Read pages visually and register highlights in PDF points.

Identify the difference between residuals on controls and errors at independent targets. Test the small isotropic prediction in a 3D room and separate a wrong reference frame from random localization noise. No patient records or medical accuracy values enter the study.

## Where the evidence applies

### Page 4

**[p. 4](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=4)    ·    §II, Eq. 1**  
Fit residual is an RMS distance over the matched controls. A target elsewhere has no role in that minimization.

**[p. 4](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=4)    ·    §II, Eq. 2**  
Use the centroids after the rotation is estimated. The tool transform must also rotate its direction.

### Page 6

**[p. 6](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=6)    ·    Eq. 10, 3D fit**  
With four controls and 2 mm independent noise per axis in one frame, the leading-order expected mean square residual is 6 mm² in either layout.

### Page 9

**[p. 9](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=9)    ·    §IV-E, Eq. 31**  
Principal axes and their spreads govern the additional rotation error at a remote query. The linearized Jacobian test gives a second calculation.

### Page 12

**[p. 12](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=12)    ·    §VI, simulations and Table I**  
This paper uses random controls inside a 200 mm cube, with targets drawn over a wider region. Our 10 m room and chosen tetrahedra are separate synthetic conditions.

### Page 13

**[p. 13](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=13)    ·    §VII, Eq. 46**  
Each squared distance from a principal axis is divided by the controls' mean squared radius about that axis. Check all 54 predictions. The formula is a small-noise expectation.

### Page 14

**[p. 14](https://rire.insight-journal.org/pubs/ieee_tmi_special.pdf#page=14)    ·    §VIII, use of residuals**  
Validate away from the fit. Independent survey data is needed to detect a common offset in the reference coordinates.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Fitzpatrick-1998 path/to/original.pdf
```

Local output  ·  `library/annotated/Fitzpatrick-1998.pdf`  
SHA-256 of the original  ·  `bdeb3958f06a7c433c9aabeda822e8b590ded169ccd1845c14d9141819858738`  
[Locations and source hashes](../provenance/reading-index.json)
