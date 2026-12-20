# Corner refinement comparisons

MF-001 is the discovery case. Reuse the two frozen corner objectives, threshold, camera and score code. Changing the black-square width is outside this particular comparison. For the five additional challenges do not feed labels, the rendered pose, shutter speed or previous image into the photometric optimizer.

|Sequence|Dictionary and input|Focal length, px|Exposure, ms|Purpose|
|---|---|---:|---:|---|
|001|36h11, native full|1800|1|Discovery|
|002|4×4, OpenCV subpixel|1800|1|Different sampling and initializer|
|003|36h11, native full|900|1|Low support and a coverage failure|
|004|36h11, native full|3600|1|Finer angular sampling|
|005|36h11, native full|1800|8|Motion smear|
|006|36h11, native full|3600|8|Smear at increased resolution|

The 0.68 px width uses the approximate blur of this renderer and the pixel aperture. Report both accepted errors and counts relative to all requested times, including missed detections. Keep the original solutions for all failures. Rerun the edge objective even if it is less competitive on the discovery case. Never interpret the results as independent trajectories, new scenes or measurements. Where exact shutter models, intrinsics, motion and unrelated backgrounds differ, require separate controls.

```bash
bash experiments/markers/windows.sh MI-001 replay1:2:1:april replay2:2:1:aruco replay3:1:1:april replay4:4:1:april replay5:2:8:april replay6:4:8:april
```
