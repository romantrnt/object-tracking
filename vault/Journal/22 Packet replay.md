*22  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a file reproduce the filter without truth?

I wrote sensor-only MCAP files for draw zero of [[Delayed fusion]], [[Transfer test]] and an extra jittered delivery schedule. The new input path accepts a decoded event list instead of synthesizing its own delays. Capture is the immediate simulated publication time and receipt is the log time. Both are relative nanoseconds.

Three files contain **1,811 messages** in total. Each recovered 420 published states. Position, velocity, rotation, estimated biases and full covariances agree with the live calculation to under $3\times10^{-14}$ in their respective units. The jitter file contains twelve adjacent reversals in IR capture order when read by receipt. One final Lighthouse delivery moved past the end, so the file has 603 messages instead of 604.

```sh
python src/capture.py
python -m pytest -q -p no:cacheprovider tests
python tools/workbooks.py 00 10
```

The [malformed-input test](../lab/tests/test_capture.py) rejects a missing prior, missing IMU epoch, duplicate, future capture, zero quaternion and negative distance. All seven regression tests passed at this stage. No messages were sent to another machine.

[Change](../lab/history/development/22-mcap.patch) · [Log](../lab/history/development/22-mcap.log) · [Audit](../lab/history/runs/dev/mcap/audit.json) · [Notebook patch](../lab/history/development/22b-mcap-notebook.patch) · [Execution](../lab/history/development/22b-mcap-notebook.log) · [[MCAP files]]

**Next.** Test the field CSV against the original scorer and deliberately remove an expected row.
