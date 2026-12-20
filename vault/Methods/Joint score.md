*Measurement    /    Human keypoints    /    Metric control*

# The same skeleton can point somewhere else

A handheld tool is a rigid body. A set of human joint centres generally does not define the wrist orientation or the attachment transform. Before evaluating a neural model as a tracking aid, give its metric exact synthetic inputs. Does a perfect result constrain the wall?

| Control | MPJPE | PA-MPJPE | PCK@50 | Tip | Wall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact | 0 | 0 | 100% | 0 | 0 |
| All joints shifted by 100 mm | 100.00 | 0 | 100% | 100 | 100 |
| One wrist shifted by 80 mm | 4.71 | 10.69 | 100% | 80 | 80 |
| Tool turned by 1°, joints unchanged | 0 | 0 | 100% | 3.14 | 87.28 |

*Distances in mm. Synthetic counterexamples scored with the [[Sources#Human pose and alignment|published SemPose-Fi metrics]]. A single 17-point frame has a 600 mm hip–shoulder diagonal. The wrist is 5 m from the plane and the coaxial lever arm is 180 mm. The wrist shift is a prediction error. It does not require an actual change in bone length.*

**What the numbers mean**  MPJPE averages 17 Euclidean distances, so an isolated 80 mm miss contributes 80/17 mm. The evaluator uses `align=False` for the raw score. PA-MPJPE first removes a fitted per-frame translation, proper rotation and scale. The fit minimizes squared residuals, so it can raise the average distance for an isolated outlier. PCK@50 accepts each joint within half the reference torso diagonal. In this example the threshold is **300 mm**.

For an orientation-only change $\theta$, the tip chord is $2L\sin(|\theta|/2)$ and the wall offset is $5\tan\theta$ metres at normal incidence. The wrist coordinates remain exact. [[Surface geometry]] covers oblique incidence, uncertainty and invalid intersections. [[Axial roll]] shows the distinct case of a spin around a coaxial beam.

## What a real model reports

Nguyen, Gian and Nguyen report 354.0 to 266.4 mm mean joint error for daily actions after adapting on unlabelled E04 channel data. This is the three-seed P1 result, 266.4 ± 5.3 mm. The P1 scene split also changes subjects from S01–S30 to S31–S40. The four held-site mean changes from 256.0 to 225.0 mm. A separate adaptation and evaluation split within E04 yields 285.7 mm. Their released single-seed checkpoint table lists 252.1 mm at BER 0.05. Those values answer different questions.

Tables V–VI separate local inference, offline adaptation and wide-area transport. A 6.85 ms local inference timing excludes the CSI capture interval. The 24.6 km network test transfers encoded observations and reports a 104.6 ms split round trip including edge computation. It does not extend the sensor's coverage. See [[Packet clocks]].

**Decision**  A body-pose model can inform an interaction study. These benchmarks do not certify the tracked endpoint, a wall-aligned ray, optical freshness or silhouette accuracy. [[56 A joint is not a beam]] retains the exact controls. The model weights were not executed and no MM-Fi participant records were used.

[Apply the landmark evaluator](../lab/notebooks/35-Landmarks.ipynb) to controlled translations and a change in device direction.

[[Radio images]] traces keypoint and dense-surface scores to their cameras, hardware and training splits.
