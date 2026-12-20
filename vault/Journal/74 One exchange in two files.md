*74  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## How many independent ranges were logged?

[[72 Which instrument came back]] raised a capacity question before the paired simulation. A direct test was available in multi-vehicle [[Shared radio|MILUV telemetry]]. I extracted only the UWB, reference and associated time records needed for the comparison, verified ZIP members and used the published antenna and anchor coordinates. No random draw enters this calculation.

The first paper annotation pass [failed a text match](../lab/history/development/74a-miluv-reading.log). I checked the lines and [rebuilt the working copy](../lab/history/development/74b-miluv-lines.patch). The preprint's table of tag counts conflicted with the experiment file. I counted distinct initiators and passive listeners separately.

The [first implementation](../lab/history/development/74c-transactions.patch) assumed every passive row belonged to the receiver named by its directory. [MT-001 stopped on that assertion](../lab/history/development/74c-transactions.log). The source actually files by transaction endpoint. After [correcting the grouping](../lab/history/development/74d-listeners.patch), all 39,087 passive rows in the first flight matched active parent transactions. In the active logs, 10,995 rows contained just 8,793 distinct exchanges. [MT-002 log](../lab/history/development/74d-listeners.log) · [Checksums](../lab/results/MT-002/manifest.json)

```bash
python experiments/paired/simultaneous.py MT-repeat
```

Requires [the three selections](../lab/experiments/paired-inputs/select_miluv.py) named in [study.json](../lab/results/MT-002/study.json). [Draw the figure](../lab/history/development/74e-plates.patch). Next, replay scalar observation opportunities through a common dispatcher. Hold the synthetic error law fixed so a schedule change remains identifiable.
