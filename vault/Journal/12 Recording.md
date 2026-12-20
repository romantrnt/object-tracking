*12  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the timeline explain the peak?

A maximum alone cannot distinguish drift during darkness from a jump on receipt. I synchronized the mechanical and estimator channels on a `motion` duration axis in [Rerun](https://rerun.io/docs/concepts/logging-and-ingestion/timelines). I kept the experiments in three recordings because a 500 Hz demo state, 100 Hz navigation state and 1 kHz hinge sample are different observations. The 3D trails are decimated independently.

| Recording | Inspect | Clock |
|---|---|---|
| [four-streams](../lab/history/runs/dev/rerun/four-streams.rrd) | Draw 0, optical deliveries stop, biased ranges keep arriving | 10 ms |
| [fixed-gain](../lab/history/runs/dev/rerun/fixed-gain.rrd) | Two tip errors and the 80 ms optical age rule | 2 ms |
| [pivot](../lab/history/runs/dev/rerun/pivot.rrd) | Contrast tip and centre IMU output | 1 ms |

`python src/recordings.py` followed by `bash tools/view-rerun.sh` wrote and opened all three. The first capture put software renderer warnings over the chart. A [revision](../lab/history/development/12b-clean-paths.patch) removed spaces in entity identifiers and set the log filter to error for screenshots. Software Vulkan on a private headless desktop is sufficient here. It says nothing about display latency on the workstation. The [first log](../lab/history/development/12-rerun.log) and [recheck](../lab/history/development/12b-recheck.log) retain the read-back evidence.

[Original patch](../lab/history/development/12-rerun.patch) · [Writer](../lab/src/recordings.py) · [[Instrument gallery]] · [[09 Parity]] · [[11 Fixtures]]

The peaks in [[Delayed fusion]] are across trials. The interactive recording shows the individual trajectory for draw zero. The hinge shows the [[IMU]] signal on a separate clock.

**Next.** Make the same numerical events inspectable one cell at a time.
