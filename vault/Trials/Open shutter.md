*Trial   /   Image formation   ·   [[Optical code budget]]   /   [[80 A small residual]]*

# How long can the shutter stay open?

Two independently identified instruments cross in front of three synthetic cameras. The central camera tests single-view depth. The outer pair observes the same 60 mm black squares with a two-metre baseline. The wall stands at $Y=10$ m, about five metres behind the tools. At 1800 px those squares span about twenty pixels. A 1.64 m/s lateral velocity sweeps about 4.7 px in 8 ms at 5 m. That distance exceeds a typical module width.

![[open-shutter.svg]]

*Fig. 07   ·   Each row uses 400 requested poses. Grey counts recovered rigid poses. Colour requires three simultaneous bounds. The two clocks are synchronized. All six rows use the same pair of simulated paths. [Source counts](../lab/results/PL-010/inputs.json)   ·   [Plot](../lab/experiments/markers/shutter.py)*

## Where the benefit appears

The decoder establishes identity. The native estimate uses its four corners, the second fits four intensity edges, and the third integrates an ideal black and white dictionary through an approximate blur. The latter estimates a homography, mean light and contrast. It refuses a half-side below six pixels. Both refinements start with the same decoded points. None can recover a missing ID. See [[81 Read the whole square]] and [[Sources#Reading coded images|sources]].

| Focal length / exposure | Decoded stereo poses | Detector | Edge fit | Module fit | Raw scores |
|---|---:|---:|---:|---:|---|
| 900 px / 1 ms | 121 | 0 | 1 | 0 | [MF-003](../lab/results/MF-003/scores.csv) |
| 1800 px / 1 ms | 392 | 45 | 111 | 392 | [MF-001](../lab/results/MF-001/scores.csv) |
| 3600 px / 1 ms | 392 | 392 | 356 | 392 | [MF-004](../lab/results/MF-004/scores.csv) |
| 1800 px / 8 ms | 277 | 1 | 29 | 142 | [MF-005](../lab/results/MF-005/scores.csv) |
| 3600 px / 8 ms | 257 | 113 | 111 | 181 | [MF-006](../lab/results/MF-006/scores.csv) |
| 1800 px / 1 ms · 4 × 4 | 392 | 0 | 77 | 392 | [MF-002](../lab/results/MF-002/scores.csv) |

Success means centre and 180 mm tip errors each within 20 mm **and** a finite wall intersection within 50 mm at capture. The latter two are diagnostic budgets. The room-position target is a maximum. Passing the count on a fraction of the stream cannot certify it. 36h11 uses AprilTag 3 at full resolution. The final row changes both the dictionary and the initial reader to OpenCV with subpixel refinement.

At 3600 px and 1 ms the extra calculation buys no additional success. With 8 ms, increasing resolution from 1800 to 3600 px actually loses 20 decoded stereo poses. It still buys 39 additional successes with the module fit. Its [median per patch](../lab/results/MF-006/service.csv) is 22.84 ms in that run. Two cameras and two instruments can require four patches every 40 ms. Cost matters even before the full search, filter and display.

## Which error does stereo remove?

At 1800 px, 1 ms, native AprilTag corners, the single central view has 396 estimates. Only 77 meet the centre target with IPPE or SQPnP. Across those estimates 395 IPPE cases have a second solution within 0.1 px in reprojection RMS but more than 5° apart in pointing direction. With the outer pair all 392 estimates meet the centre target yet just 45 wall hits pass. The paired cameras buy translation accuracy here. [Full solver comparison](../lab/results/MG-001/scores.csv) · [Per request](../lab/results/MG-001/poses.csv.gz)

In the noiseless camera model points on the ray use $u=fX/Z+c_x$. Stereo depth is $Z=fb/(u_L-u_R)$. A few pixels across a small plate also encode the direction of its normal. Error in this second measurement is amplified at a distant wall. [[Frames and units]] works through the lever arm.

At 5.02 s [both centre projections overlap](../lab/results/MI-001/s1-60-1-APRILTAG_36h11-reference.csv). Six single-view solver rows place the reported corner set closer to the other footprint. Those rows reduce to three exposures and a single instant. The front plate still carries code 17. Treating nearest footprint as a trusted device label would confound rounding with a swap. [[Device identity]] defines the downstream key.

[[90 When refinement stops helping]] records the test boundary. [[Transfer test]] shows why even a good capture-time score must be qualified in a moving stream.


[[Printed border]] tests the decoding and calibration assumptions with physical images from TUM VI.

[[Camera service]] changes the renderer, repeats the solo exposures and charges processing before the next output.

[[98 A width the camera can see]] estimates blur and separates a changed Jacobian from extra degrees of freedom.
