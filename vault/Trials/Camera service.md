*Synthetic stereo    /    XI-002 → XS-002  ·  XR-001 → XS-003    /    Real contrast control GU-001*

# The same camera can cost more when a second hand arrives

At 25 stereo exposures per second the worker has 40 ms to keep up. A second clock starts at capture. [[Presentation time]] allows at most 30 ms of age for a current output. A job can meet the first condition and still miss the second.

## A different image generator

Two 2048 × 1152 pinhole cameras look along room +Y from $x=4,6$ m, $z=1.5$ m at $y=0$ with focal length 1,800 px. Each sees two 60 mm plates about 5 m away. Inverse projection, 16 subpixels and five samples over the exposure approximate a moving opaque pattern. Both panels share the same image. Code, lighting and depth determine a collision. The detector gets no object coordinates. [Source and seed 72691](../lab/results/XI-002/setup.json) · [Renderer](../lab/experiments/markers/independent.py) · [Image hashes](../lab/results/XI-002/room-exposures.csv).

Each cell counts the 400 requests passing **all** of 20 mm centre, 20 mm offset tip and 50 mm wall hit at the left shutter midpoint. Misses remain in the denominator. Native denotes AprilTag 3. Edge is the tested line-based adaptation, and modules use the complete pattern objective from [[Open shutter]]. The field labelled room remains a synthetic image with broad gain variation, read noise and a tone curve.

|Condition|Native|Edge|Modules|
|---|---:|---:|---:|
|Plain, 1 ms|38|116|387|
|Variable light, 1 ms|203|14|302|
|JPEG quality 60|166|8|280|
|8 ms exposure|66|6|160|
|Right camera 3 ms late|173|15|270|
|Blur σ 1.10 px|56|7|117|

[Counts](../lab/results/XS-002/counts.csv) · [Paired exposures](../lab/results/XS-002/paired.csv) · [Individual solutions](../lab/results/XS-002/poses.csv.gz). The last four rows change one factor each relative to variable light (blur σ 0.60 px). In the reference row, OT-17 deteriorated from 175 to 145 successes under refinement. OT-42 improved from 28 to 157. Alone OT-42 produced 200 poses with 163 successes under refinement. A second plate cost 12 poses and six successes. A 30 mm common translation or an incorrect binding spoiled every admitted centre despite unchanged pixel fits. See [[Check points]] and [[Device identity]].

## Reading a fraction of the picture

The proposal scan halves both dimensions, takes a 5 × 5 local intensity range above 48 out of 255 and dilates once. Components grow a 12 px margin and merge. More than 120 contours or over 55% area triggers a full read. The 3,200 image digests matched the full pass. All 5,437 registered detections survived with corner change under 0.000165 px. Six foreign detections disappeared. Cropping can therefore change the candidate set. [Every comparison](../lab/results/XR-001/audit.csv) · [Area and exceptions](../lab/results/XR-001/summary.csv).

|Variable light, two plates|Median ms|P95 ms|P99 ms|
|---|---:|---:|---:|
|Scan full pair, fit modules and pose|842.44|949.35|992.72|
|Scan proposals and solve native|6.70|7.88|8.51|
|Scan proposals, fit modules and pose|21.69|26.46|27.26|

[Full timings](../lab/results/XS-002/cost.csv) · [Reduced timings](../lab/results/XS-003/cost.csv). Serial sums of measured CPU work on this host, excluding rendering, transmission and the filter. Proposals kept a mean 0.43% of the simple field. Both the search and the module implementation changed.

**Try real texture.** On [[Printed border|TUM VI]] every one of 2,432 real images fell back to the full field. In alternating order the median per lens increased from 15.79 to 16.15 ms on cam3 and from 22.00 to 22.68 ms on imu4, with identical detections. [Measurements](../lab/results/GU-001/contrast.csv) · [Summary](../lab/results/GU-001/summary.csv). Different resolution, camera and pattern make this a test of the proposal assumption only. A real room needs an image-level throughput test including background detail and the arrival of a second device.

[[Two hands on one clock]] feeds these image solutions and timed jobs into the shared receiver.
