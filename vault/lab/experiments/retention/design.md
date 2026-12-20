# Time left for a packet

Use the independent 15-state square-root filter in the installed Object Tracking laboratory. Baseline epochs are 10 ms. A request is made at the end of every inertial sample. Keep both optical streams through nominally clear periods. Remove their captures in [1.50, 3.50) s for a second condition. Their fixed delays of 10 and 20 ms remain within *every* buffer. The 20 UWB bursts in the controlled interval have identical capture indices in both conditions. Each has nine 60 mm SD ranges. Match all noise draws before adding 450 mm to ranges N1 and N5.

## Questions fixed before inspecting the outputs

1. Does a physically bounded replay agree with the offline filter given the same accepted history? Reject over-age bursts before mutation, admit a burst exactly on the age boundary, check all output ticks, and never rewrite earlier outputs. Treat each released epoch as a separate request.
2. Does retaining more history improve today's output? Compare no RF, clean RF, RF with a positive shift on two links and the same shift with per-link innovation gating. Use paired tip maxima during the 2 s window and over the entire request horizon. Show means and raw distributions as well as the single largest error. A noisy tail must remain visible.
3. Which values change when the view is clean? Keep the same radio packets and compare with both optical streams available. A single late burst is also isolated from all other bursts, with early, middle and end-of-blackout captures.
4. When do the correction and the light arrive? Record time of capture, receipt, filter start and completion, and a scheduled light time. Time single-draw service on this computer. Use a separate sequential queue model to replay the measured service trace, hold a 10 ms compute deadline then add 20 ms before exposure. Account for missed deadlines and withheld poses. Do not infer physical photon latency.

## Controls

Main noise seed 6319, paired 32 draws, the source's original trajectory and lever arms. A second independent draw set and a stress trajectory may be used for transfer. Radio delays in a synthetic trace span 50–280 ms, with deliberate reordering. No estimation step reads the future. The trace is a chosen intervention, without transport measurements. Count capture age against budgets 20, 50, 80, 120, 200 and 280 ms. An unbounded offline reference uses all arrived events. Hold the optical delays fixed to avoid conflating loss of optics with loss of radio.

The tip and centre have separate 20 mm sample limits. A 50 mm limit on a 30 ms forecast is an illustrative wall diagnostic. Use all 420 requested ticks per trajectory and report the 415 after the first five warm-up ticks separately. If the response policy is enabled, require optical capture age at most 80 ms and predicted tip RMS at most 20 mm, plus a valid forward wall intersection. Display validity and the estimator's unrestricted quality are different outputs. The decision sees none of the scored errors.

The raw range and gyroscope inputs are synthetic. Existing recordings do not include a synchronized camera-radio-IMU time series for the proposed room. Keep the processing experiment separate from any transport specification.
