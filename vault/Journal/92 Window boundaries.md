*92  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## How much of the process noise has a physical reference?

The TUM VI paper gives a stationary experiment and a second, deliberately more conservative configuration for tracking. [[Square root ESKF]] has its own synthetic noise model. I wanted to compare all three in continuous units before attributing an outage tail to a particular IMU.

[Predeclared test](../lab/experiments/markers/static.md) · [Acquisition code](../lab/history/development/92a-static.patch) · [Header](../lab/history/development/92a-static.log) · [Transfer record](../lab/history/development/92b-source.log). A NumPy file needs 5,117,720,464 bytes. The bag would increase the download by several times without adding a sensor channel needed by this check. Save one header and 77 losslessly compressed, byte-shuffled blocks. Each can be reconstructed independently. The acceptance condition is a digest over the original stream in sample order. No sample thinning.

For cluster length $m$, calculate the difference of adjacent non-overlapping cluster means at every starting index. For $N$ samples that gives $N-2m+1$ differences. The Allan deviation is their RMS divided by $\sqrt{2}$. A storage boundary must never truncate a window. The [implementation](../lab/history/development/92d-windows.patch) carries the required prefix across reads. The axes share timestamps, so a common discontinuity cannot be averaged down as independent sensor noise.

### Control before the large calculation

[AllanTools loader](../lab/history/development/92c-allantools.patch) · [Wheel check](../lab/history/development/92c-allantools.log) · [Test output](../lab/history/development/92d-windows.log). Constant rate, ramp, white noise and arbitrary storage boundaries passed. For the first 262,144 samples the library and the streaming calculation agreed in 186 comparisons across six axes. Largest relative difference $4.64\times10^{-13}$ or less. This checks the estimator and its indexing. It does not validate long-window fits or a real handheld device.

```bash
python experiments/markers/static_source.py
python experiments/markers/allan_wheel.py
python experiments/markers/static_allan.py --check
```

The short prefix is sufficient for the control. The source fetch continues separately. The long-run analysis requires a verified stream, measured cadence and an explicit choice of axes. [[Printed border]] uses two different recording sessions from the same benchmark.
