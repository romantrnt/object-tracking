*Image formation    /    MC-001    ·    Synthetic*    ·    [[79 A code and a path]]    ·    [[Sources]]

# Are two printed identities equally visible?

A durable device ID has no reason to equal its optical code. Register them separately. A substitute marker must be calibrated against the complete imaging path. Keep a binding stable for the visit, and never learn it from who crossed first.

![[label-exchange.svg]]

*Each row changes either the path or the printed symbol. Near is OT-17, far OT-42. Numeric code values refer to different bit patterns in each dictionary. Columns vary both payload and implementation. The third control runs the OpenCV reader on the same AprilTag inputs.*

## What the camera sees

Two instruments cross four times in one 1024 × 576 image. The centreline camera at (5, 0, 1.5) m faces +Y. A 60 mm black-bordered square projects to about 11 pixels at 5 m with $f=900$ px. The AprilTag 36h11 payload and border occupy eight modules across the side. The 4 × 4 ArUco payload and its border occupy six. Each simulated target has another 12 mm of white margin on each edge.

These are unlit planar targets on a grey field. The model uses a 1 ms global exposure, seven samples across the aperture in time, sixfold spatial supersampling, Gaussian blur of 0.6 px and read noise of three gray levels. It omits fingers, illumination gradients, electronics, distortion and the tracked body outside the plate. Foreground white margins can obscure the farther code. Both bodies retain the same motion and IMU origin in [[Two independent outputs]] with a 20 ms phase shift. [Renderer](../lab/experiments/markers/images.py) · [exchange control](../lab/experiments/markers/counter.py)

| Registered reader | Near 17 | Near 42 | Far 17 | Far 42 |
|---|---:|---:|---:|---:|
| OpenCV, 4 × 4 | 177 / 177 | 148 / 148 | 150 / 146 | 115 / 111 |
| OpenCV, 36h11 | 40 / 40 | 8 / 8 | 5 / 4 | 0 / 0 |
| AprilTag 3, 36h11 | 147 / 147 | 6 / 6 | 21 / 21 | 0 / 0 |

*Solo / simultaneous successes out of 200 exposures. OpenCV uses subpixel refinement. AprilTag uses the full image, permits two bit errors and sets minimum white–black difference to 25. The same raw 36h11 image goes to both detectors. The two registrations are configured before the trial. Exchanging labels here preserves the identity of each physical path, unlike the live substitution fault in [[77 The crossing between exposures]].*

[Source table](../lab/results/MC-001/contrast.csv) · [per-frame digests and scores](../lab/results/MC-001/exposures.csv) · [all detections](../lab/results/MC-001/decoded.csv) · [design](../lab/results/MC-001/design.json)

## Why this matters

A correct answer requires exactly one instance of that registered symbol and a centre within 3 px of the true image centre. Only the scorer sees the reference. At 5 m an offset of 3 px can already correspond to roughly 16.7 mm in the image plane. A decoded identity still leaves depth, attitude and lever-arm uncertainty.

In these images the second instrument cost at most four successful readings. Changing the code on the same near trajectory cost up to **141**. No wrong emitted registered ID or absent instrument was scored in the control. These are 200 dependent positions on one motion, with two particular symbols. They give no general false-positive bound or ranking of tag families. Test other rotations, code pairs, backgrounds, lighting, motion and viewpoints before assigning equal capability. [[Identity loss]] · [[Pixel reconstruction]] · [[Field protocol]]

A decoded square can have two nearly equal projections. [[80 A small residual]] tests where those solutions land on the wall.

[[81 Read the whole square]] tests an intensity fit on 1,188 detected patches and a deliberately small-marker control that loses every refined pose.


The complete six-way comparison in [[Open shutter]] includes the hardware trade between exposure and angular sampling.
