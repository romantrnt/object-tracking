*83  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Is a familiar room helping the classifier?

[[Radio images]] follows two pose papers back to one acquisition. A camera-labelled surface score and a classified movement both depend on the physical layout and the split. [[Room transfer]] found a large change with an extremely randomized forest. Its features are designed by hand. Hold the records fixed and challenge that choice with a separate temporal representation.

### Inspect the alternatives

The first two papers share a data lineage yet describe different same-layout partitions. The Wi-Vi prototype and RF-Pose observe different physical quantities. A figure showing RF sensitivity to future frames motivated a prefix test. In the SenseFi preprint, Table III (p. 9) reports 71.70 for ResNet-18 on Widar. The paragraph beside Fig. 9 (p. 11) refers to 17.91%. No cause is established here. A ranking from that text cannot settle this comparison.

[Body metrics](../lab/history/development/83a-body-metrics.patch) · [hardware and time](../lab/history/development/83b-which-radio.patch) · [benchmark](../lab/history/development/83g-same-cohort.patch) · [[Sources#A person and an instrument|papers, page marks and code]].

### Freeze the test

Use the same unpadded 741-packet records as [[Local radio calibration]]. Two outputs per clip length are useful. At 100 packets an action may have barely begun. At 741 packets a correct answer can be too late to help an interaction. At the median packet interval these span roughly 1 and 7.4 seconds. The first sample starts an archived clip. Its offset from real motion onset is unknown.

[Design and extraction change](../lab/history/development/83c-clean-prefix.patch) · [prefix digests](../lab/history/development/83c-clean-prefix.log) · [models and locked versions](../lab/history/development/83d-order-probe.patch) · [repeatability](../lab/history/development/83d-order-probe.log).

I chose a multivariate convolutional transform with a ridge classifier because it consumes all amplitude channels and needs no source weights. Per-matrix normalization follows the public ESP-Fi loader, restricted to the observed prefix. Reusing its neural training loop would change the scope of the holdout. A package dry run exposed dependency changes, so I isolated aeon 1.7.0 in a separate Python 3.13 environment. A first highlight check also [caught an ambiguous text match](../lab/history/development/83e-temporal.log). A [unique clause](../lab/history/development/83f-temporal-mark.patch) preserves the multivariate caveat.

```bash
python experiments/sequence/cache.py
python3.13 -m venv .runtime/air-method
.runtime/air-method/bin/python -m pip install -r experiments/sequence/requirements.txt
.runtime/air-method/bin/python experiments/sequence/models.py SQ-probe --probe
.runtime/air-method/bin/python experiments/sequence/models.py SQ-001
```

The cache reads authorised public matrices with [the established parser](../lab/src/esp.py). Every matrix digest is checked. In the probe, changing all later packets leaves the first 100 unchanged. Repeated fitting yields identical probe features. Whole-packet shuffling keeps simultaneous subcarriers together. Seed 12701 fixes the transform, 4103 fixes packet permutations, 84311 plus the fold fixes a training-label negative control. [Configuration](../lab/results/SQ-001/setup.json) · [scoring code](../lab/experiments/sequence/models.py).

### First checkpoint

With both site and participant excluded, all **2,236** long-prefix tree decisions reproduce the [original held-out series](../lab/results/wifi/c3-sensitivity.csv). It gives 1,115 correct, falling to 339 on the short prefix. Known-site repetition folds give 1,833 and 558. The temporal fits are a separate step. Check the final ledger and the shuffled training labels before interpreting any difference. The seven classes describe activity. Neither occupancy nor optical loss is among the labels.

**Result.** [[89 The missing controls]] verifies the completed sequence experiment and [[Packet order]] reports both positive and negative controls.
