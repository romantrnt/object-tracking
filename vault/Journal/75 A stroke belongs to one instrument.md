*75  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Does the second device interrupt the first?

[[72 Which instrument came back]] defined the test. I first wired a versioned, device-keyed [consumer](../lab/experiments/paired/wire.py) and tested missing, reordered and stale packets through it. Two weaknesses appeared before the room calculation. A packet could pass a message age check with evidence that was already too old on arrival. A closed visit could be reopened by data. [First test](../lab/history/development/72b-stream.log) · [next test](../lab/history/development/72c-consumer.log) · [visit fix](../lab/history/development/72d-visit.patch) · [receiver retest](../lab/history/development/72d-visit.log). Apply age at consumption and let only an explicit control event change the visit. Keep timeouts local. See [[Device identity]].

## A hidden asymmetry

Two synthetic bodies cross in projection four times with at least 0.50 m between centres. A 0.198 m bounding radius leaves at least 104 mm clearance. [Geometry and input counts](../lab/history/development/75a-room.log) · [source](../lab/history/development/75a-room.patch). On the first visit trace the receiver discarded seven late observations and gave the same answers with reversed order. The continuously present device still accumulated 106 separate segments with the trigger held. [Trace](../lab/history/development/75b-routing.log)

The two devices received the same number of clear-view observations. A camera and a sweep could still age together. I tested [phase offsets](../lab/history/development/75c-phase.patch) and [enumerated all 16 schedules](../lab/history/development/75d-burst.log) on a 10 ms grid. With the sweep fixed, one object per exposure and a 20 ms minimum interval, at most three of four requests have fresh evidence for both devices. The two passing staggered phases require a 10 ms burst. One simultaneous exposure at 20 ms within the 40 ms cycle with separately decoded results delivered 10 and 20 ms later covers all four slots in the ideal model. Timing margins still need testing.

## Run DP-001

[Plan](../lab/experiments/paired/design.md) · [assumptions and seeds](../lab/results/DP-001/assumptions.json) · [initial evaluator](../lab/results/DP-001/source/evaluate_pair.py). Independent noise roots 308221 and 935371. For a fresh directory use

```bash
python experiments/paired/evaluate_pair.py DP-repeat
```

The [run log](../lab/history/development/DP-001.log) reached 66/66, then the pandas expression inside a lambda could not resolve the outer device variable. I replaced it with a unique two-column index. [Postprocessing change](../lab/history/development/75f-summary.patch) · [checks](../lab/history/development/75f-summary.log). `python experiments/paired/complete.py DP-001` checked 3,340 per-device rows, 1,414 joint rows, 116 streams and 10,860 recovery rows before completing the summary without rerunning the filter. [All 18 paired digests agree](../lab/results/DP-001/parity.csv). [Manifest](../lab/results/DP-001/manifest.json).

The projected overlap control missed the actual common exposures. Its apparent success provides no test of merged images. Next shift the crossing relative to the camera and verify the serialized responses independently.
