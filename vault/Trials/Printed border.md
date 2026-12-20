*Trial   /   External images   ·   [[Sources#Wide-angle stereo and inertial noise|Schubert et al.]]*

# Count the black cells before counting measurements

A board at rest and a moving pair of cameras reverse the optical arrangement of [[Open shutter]]. This still tests whether image corners can encode dimensions faithfully. [TUM VI](https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset) supplies physical stereo recordings and a fixed grid. No handheld tool is present. There are 36 codes in a 6 × 6 lattice. The black square is nominally 88 mm wide. A 30% gap gives a centre pitch of 114.4 mm.

## What the five readers see

The unit below is **one code in both images at the same capture time**. A pair can contribute many codes. Each row processes every frame. The number of printed cells is the same in both sequences, but some remain outside the field of view. Dividing by 36 times the number of frames would confound visibility with detection.

| Reader | Slow · 337 pairs | Fast · 879 pairs |
|---|---:|---:|
| Default one-cell AprilTag print | 0 | 0 |
| AprilTag 3 · two-cell print | 35 | 190 |
| Same reader · exposure scaled per image | 957 | 23,870 |
| OpenCV · two-cell print | 3,774 | 6,488 |
| AprilGrid 0.5.0 · two-cell print | 4,772 | 7,231 |

Every reader used the same 16-bit exports. The standard conversion first maps 0–65535 linearly into 0–255. The third row instead divides by the image's 90th intensity percentile and saturates above it. That choice came from a short pilot including both sequences. No claim of a blind scene test follows. The 36h11 bit words stay unchanged. Changing the sampling grid from eight to ten cells moves the six data cells inside two black rims on each edge. Newer reader conventions were tested with all 36 codes in all four rotations. [[91 Read the border]] documents the diagnostics.

[Slow exposures](../lab/results/TV-001/cam3-frames.csv.gz) · [Slow corners](../lab/results/TV-001/cam3-corners.csv.gz) · [Fast exposures](../lab/results/TV-001/imu4-frames.csv.gz) · [Fast corners](../lab/results/TV-001/imu4-corners.csv.gz) · [Winding control](../lab/results/TV-001/winding.csv)

## Depth without a known-size constraint

The first camera looks along ray $a$, rotated into the second frame. Its origin in that frame is $t$. The second ray is $b$. Solve for the closest points $t+s a$ and $r b$ with positive $s$ and $r$. Their midpoint is the reconstructed corner. The 101.087 mm stereo baseline sets the scale. The side length enters only after triangulation. Unproject using the authors’ equidistant lens model, including rays beyond the forward hemisphere. [Solver and round trip](../lab/experiments/markers/grid_rays.py) · [Tests](../lab/history/development/91j-rays.log)

A low angular residual perpendicular to the epipolar plane still permits displacement along an epipolar line. Thus the tests include side length and neighbouring pitch. The former is sensitive to a systematic shift of all four edges of each square. The latter can look good despite that shift. Printed dimensions, compressed lens models, board flatness and synchronization limit interpretation. [[Pixel reconstruction]] uses a separate synthetic camera with a known pose.

*Data credit   ·   D. Schubert, T. Goll, N. Demmel, V. Usenko, J. Stückler and D. Cremers. TUM VI, IROS 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis converts intensity, detects codes, and recomputes geometry.*

[[Camera service]] tests a contrast shortcut on every frame of both sequences.

[[Square size]] checks stereo scale and tests the effect of restoring rejected corners.
