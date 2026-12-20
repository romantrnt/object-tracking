*Trial I   /   Label assignment after triangulation*

# A correct coordinate under the wrong name

First exchange the two visible labels farthest apart along the body over $2\le t<3$ s. This intervention operates after 3D reconstruction, so it tests association independently of spot detection. At 100 Hz exactly 100 slots are affected.

A rigid fit without a gate produced a tip P95 of 362.46 mm and 100 missing wall hits. A 3 mm shape RMS rule rejected all affected slots and 55 clean ones. The apparently smaller P95 among accepted poses conceals 155 interruptions.

## A bounded repair

For the original mapping and each of 28 possible pairs, require that both proposed LEDs are present, fit a proper rotation, then score 3D shape RMS. Admit the best if its error is below 5 mm and below 60% of the next admissible error. There is no reference pose in the decision. Do not apply a tentative assignment to a missing marker. [[17 Pixel fit]] records the SVD failure that motivated the guard.

| Stress | Slots | Retained | Wrong retained | Missing |
|---|---:|---:|---:|---:|
| Fixed one-second exchange | 601 | 601 | 0 | 0 |
| Clean control | 4,808 | 4,802 | 0 | 6 |
| Random single pair | 4,808 | 4,802 | 0 | 6 |
| Two disjoint pairs | 4,808 | 0 | 0 | 4,808 |

*The last three rows use eight new noise draws, seed 80361. Each tick has its own random pair or pairs. The route, visibility and lens fit are shared.*

The second exchange is outside the search model. Suppressing the whole stream prevents false acceptance on this sample but supplies no tracking. This test exchanges marker labels on a single wand. A room with two wands swapping object IDs needs a separate data-association experiment.

[Decision records](../lab/results/camera/identity-frames.csv) · [Settings](../lab/results/camera/identity.json) · [Summary](../lab/results/camera/identity.csv) · [Initial failures](../lab/results/camera/frames.csv) · [[Pixel reconstruction]] · [[Release rule]]

For an exchange **before** pose estimation, see [[One camera]]. The [[Eight image points]] experiment tests the extra ambiguity of a different exchange in each view.

For an exchange of **entire devices** use [[Device identity]]. A rigid marker set can fit perfectly while carrying the other device's name.
