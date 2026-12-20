*77  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Did the camera actually see an overlap?

I decoded the saved streams independently of the scorer. [Parser change](../lab/history/development/76a-parse.patch) · [log](../lab/history/development/76a-parse.log) · [by device](../lab/history/development/paired-stream-check.csv). All 25,600 requested packets in 16 first-draw scenarios carried the expected destination, including absent devices. That checks the envelope. In a deliberately unsafe camera-only control that sorts by position, **161 inputs per device went to the wrong history**. All 791 current samples per device failed the joint centre, tip and wall check. A plausible but transposed optical code produced 67 wrong inputs per device, despite valid packets.

In [[75 A stroke belongs to one instrument]] the projected patches overlapped only *between* the shared exposures. I shifted motion by 0, 10, 20 and 30 ms with the sensor schedule fixed. Four crossings were now sampled in each of the last three cases. With 20 ms shift and explicit suppression they fell at ticks 22, 262, 502 and 742. The patch diameter is 60 mm. [Projection and merge mask](../lab/results/DC-002/cross-2.npz) · [experiment](../lab/history/development/76b-cross.patch)

## Which identity can be corroborated?

A second optical path can bind a centre to a known receiver. Only already delivered sweep poses no older than 60 ms enter the assignment. Reject nonunique row or column matches, then compare the independently decoded camera symbol. In a second policy only missing symbols can be repaired. [Solver](../lab/experiments/paired/corroborate.py) · [design and conditions](../lab/results/DC-002/assumptions.json).

DC-001 stopped on the 120 mm sweep offset. The solver correctly made different decisions for different noise draws. My vectorized estimator had assumed a common route. [Failure](../lab/history/development/DC-001.log). I added per-case checkpoints and a scalar fallback whenever a routing decision splits the batch. [Patch](../lab/history/development/76c-by-draw.patch) · [eight tests](../lab/history/development/76c-by-draw.log). DC-002 completed all 29 cases. [Run](../lab/history/development/DC-002.log) · [decisions](../lab/results/DC-002/association.csv) · [scores](../lab/results/DC-002/per-draw.csv) · [manifest](../lab/results/DC-002/manifest.json).

```bash
python experiments/paired/inspect_stream.py runs/DP-001
python experiments/paired/crossing.py DC-repeat
python experiments/paired/statistics_pairs.py runs/DP-001 runs/DC-repeat runs/DS-repeat
```

Roots 308221 and 935371, 32 noise draws per condition. [Paired analysis](../lab/experiments/paired/statistics_pairs.py) resamples whole matched draws 5,000 times with seed 220945. [Output](../lab/history/development/76d-scores.log) · [rules](../lab/results/DS-001/config.json). See [[Two independent outputs]] for coverage, identity and release failures. The common swap breaks both bindings. The next question is whether a correctly attributed answer is still fresh by the time it is used.
