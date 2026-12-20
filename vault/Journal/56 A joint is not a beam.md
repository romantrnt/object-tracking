*56  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a pose benchmark test the endpoint?

**Motivation**  [[Room transfer]] concerns action codes. Newer cross-environment work reports 3D keypoints. Check the evaluation contract before treating a percentage or millimetre value as tool accuracy.

**Reading and implementation**  Inspected the paper, P1 configuration, feeder, evaluator and the separate published checkpoint table in [[Sources#Human pose and alignment|SemPose-Fi]]. While raw receiver checks ran, a highlight [crossed a line break](../lab/history/development/56a-sempose.log). A shorter [selector](../lab/history/development/56b-sempose-focus.patch) produced [ten verified highlights](../lab/history/development/56b-sempose-focus.log) in a working copy. The original is unchanged.

**Test**  `python src/joints.py` · [construction](../lab/src/joints.py) · [MIT metrics](../lab/src/sem_metrics.py) · [change](../lab/history/development/56c-joint-controls.patch) · [run](../lab/history/development/56c-joint-controls.log) · [landmarks](../lab/results/wifi/landmarks.npz) · [results](../lab/results/wifi/keypoint-control.csv). Deterministic, no model inference or participant input.

**Result**  The exact same joints admit wall points 87.28 mm apart. A separate translation test gives zero Procrustes-aligned error with a 100 mm room error. [[Joint score]] explains the limits. The pose model could provide context, but a tip claim requires a tracked transform and an independent reference.

**Next**  Separate software support, device-specific packet access, motion sensing and standardized measurement capabilities.
