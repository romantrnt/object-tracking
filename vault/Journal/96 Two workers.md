*96  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## How much time belongs to the other instrument?

[[Two hands on one clock]] gave two different causes of a gap. The rear plate can be hidden, or a visible plate can cost enough CPU time to make both late. Keep every pixel and all pose weights fixed. [Plan](../lab/experiments/markers/concurrent.md).

### Fit the same objective faster

A compiled [whole-pattern solver](../lab/history/development/96a-speed.patch) keeps only cells with Gaussian support within nine standard deviations, reuses the intensity table, and solves a column-scaled normal system. If a pivot is too small, fall back to the earlier SVD routine. Two toy images test missing contrast and inadequate size. [87 pilot fits](../lab/history/development/96a-speed.log) agreed on every decision. The reference field took 3.03 ms per tag in the previous implementation and 0.90 ms in this pass at the median.

[Alternate serial and two-worker execution](../lab/history/development/96b-workers.patch) · [First 56 pairs](../lab/history/development/96b-workers.log) · [Complete benchmark](../lab/history/development/96c-throughput.log). The timer brackets task submission, reading, assigning, fitting and the final two-view solves. It excludes data generation and the post-hoc reference checks. Separate AprilTag state per lens. The serial and parallel modes returned identical numbers. Against XS-003 the largest differences were below $5.05\times10^{-11}$ px, $4.78\times10^{-10}$ mm and $6.80\times10^{-10}$ degrees. No SVD fallback among 5,437 detections. [Every fit](../lab/results/XB-001/comparisons.csv).

### Charge what was measured

[Receiver change](../lab/history/development/96d-chain.patch) · [Failed sparse probe](../lab/history/development/96d-chain.log). A sparse probe was missing its second clock slot. Looking it up as a full run raised a key error. I [made absent pilot calls explicit](../lab/history/development/96e-sparse.patch) while retaining the exhaustive input requirement for a full run. [Probe](../lab/history/development/96e-sparse.log) · [60 complete policies](../lab/history/development/96f-delivery.log).

```bash
bash experiments/markers/quick.sh
python experiments/markers/quick.py
python experiments/markers/service_bench.py XR-001 XS-003 XB-repeat
python experiments/paired/image_chain.py XB-repeat XE-repeat2 --workers
```

[[Concurrent cameras]] reports the receiver results. Replaying the recorded XB-001 costs is the deterministic check. New timing measurements depend on host load. The large defocus failure survived this improvement. The next test should use image evidence available at receipt to protect the attitude update.

### A slow range request

The stationary NPY transfer from [[92 Window boundaries]] stopped committing new blocks after block 33. I added [resumable HTTP ranges](../lab/history/development/96g-transfer.patch). [The next unused block](../lab/history/development/96g-transfer.log) finished in 60.44 s. I stopped the earlier transfer alone after checking the [last committed blocks and progress](../lab/history/development/96h-range.log), then [resumed](../lab/history/development/96i-resumed.log) with 34 saved blocks. Reassemble in byte order and verify the whole-file checksum before using the long-run results.
