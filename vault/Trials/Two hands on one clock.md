*Two-device receiver    /    XE-001    /    synthetic measurements with recorded CPU service times*

# Two hands on one clock

[[Two independent outputs]] tested a fixed allocation. Here the same two arms pass through the image reader in [[Camera service]]. The number of visible objects now changes how long a shared exposure takes to process. This is a direct test of the difference between preserving an ID and preserving a service.

## What the application receives

1. Decode either or both registered IDs. Load only the solved poses, their capture indices, case and observed computation times. A discarded or missing camera solution stays missing. The separate sweep is an idealized pose, and the range and inertial signals are synthetic. A mask removes observations **after** processing. No cloth or light transport was simulated.
2. Queue a stereo job every 40 ms. Add 2 ms of transport and round up to a 10 ms tick. Use historical insertion within 120 ms, then project the state one tick to the screen. Filter and display budget is assumed. A 21.7 ms job first contributes at an age of 40 ms. The default marks it predicted unless a fresher absolute optical time is available.
3. Present 799 times per 8 s visit, 32 shared noise draws, two IDs. That gives **51,136 device requests** and **25,568 paired instants** for continuous visits. All draws use one image stream per condition. The defaults use camera standard deviations 4 mm and 0.18°, sweep 7 mm and 0.30°. These inherited weights have no calibration against the new images. Seeds 308221 and 935371, phase shift 17. [Configuration](../lab/results/XE-001/setup.json).
4. Current requires age ≤30 ms, preview permits up to 80 ms, and the stricter [[Release rule]] waits for 20 ms of uninterrupted current output and a 7 mm uncertainty gate. A wrong sample breaches either 20 mm position limit, lacks a wall intercept or misses it by more than 50 mm. The orientation error remains a separate output.

|Clear view, sweep available|Current per ID, summed|Wrong among current|Both correct together|
|---|---:|---:|---:|
|Synthetic pose, fixed|50,560|7|25,273|
|Native corners, serial|49,344|16,628|7,660|
|Modules, fixed 10 ms|49,792|0|24,512|
|Modules, ideal parallel|37,568|0|18,592|
|Modules, serial|25,664|0|12,704|
|Full field, serial|25,344|55|12,622|
|Sweep without camera|25,344|55|12,622|

[Per ID](../lab/results/XE-001/counts.csv) · [Paired instants](../lab/results/XE-001/joint.csv) · [Queue](../lab/results/XE-001/jobs.csv) · [All draws](../lab/results/XE-001/draws.csv.gz). Here fixed means an assumed 8 ms job and 2 ms transport. The full-field queue loses every useful camera update. Native corners deliver more current states but their absolute attitude error is often inconsistent with the assumed camera noise. The old guard still admits 15,505 wrong outputs under that condition.

## Who pays when the second device arrives?

Under serial module fitting and clear view each device alone supplied 18,976 of 25,568 requests. Together OT-17 supplied 12,960 and OT-42 supplied 12,704. Only the latter lost decoded poses at crossings. Even OT-17 lost 6,016 current outputs to timing. During the other's repeated departures and returns, the survivor delivered 14,176 for OT-17 or 13,920 for OT-42. Reversing dispatch order reproduced both histories exactly. No wrong routing was observed under the fixed physical bindings. The receiver rejected 94 late or absent-visit inputs across the schedules, including order controls. [State digests and routing](../lab/results/XE-001/route.csv) · [Returned packets](../lab/results/XE-001/room-photo-serial-dual-clear-first/poses.jsonl.gz) · [Reacquisition](../lab/results/XE-001/recovery.csv).

In the mixed blackout serial module case, 15,456 current records included 13 wall failures. Guarding left just 160 and no mistakes during continuous visits. Under repeated OT-17 visits the guard admitted six mistakes in 1,344 records. A previous zero in [[Release rule]] was confined to a different observation model. During mixed loss the 8 ms shutter gave 1,059 wrong current states and defocus gave 3,489. Each is a separate synthetic challenge. [Time trace for draw zero](../lab/results/XE-001/presentation.csv.gz) · [Receiver implementation](../lab/results/XE-001/source/image_chain.py).

**Decision.** Preserve per-ID routing, visit cancellation and explicit predicted status. Test bounded image service with two instruments present. Validate the angular noise model and recovery rule separately. A single-device timing result cannot qualify this link.

[[Concurrent cameras]] measures a real two-worker implementation and revisits both solo comparisons.
