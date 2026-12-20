*84  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# The discontinuity at 3.87 seconds

**Question.** Could a plot accidentally reattach an old stroke after a quick return? An estimated position can survive as a number inside a filter even when the receiver has no authority to use it.

The encoded [stream](../lab/results/DP-001/visits-first/poses.jsonl.gz) alternates device order. Decode the packets with [[Device identity|the consumer's validation rules]], separate by ID, take the requested time, and recompute each finite hit from the issued tip and beam. No truth positions are drawn. Draw light paths for the remainder of the recorded session solely for orientation. In a running application the future is unknown.

| Producer time | OT-17 | OT-42 | Effect on the wall |
|---|---|---|---|
| 3.87–3.88 s | Current | Absent | Close the second stroke |
| 3.89–3.99 s | Current | Visit 2 acquiring | Two old packets expire at and around the boundary |
| 4.00 s | Current | Current | Start a new stroke |
| 4.27 s | Current · visit 1 | Current · visit 2 | Two valid intersections |

[Issued and internal errors](../lab/results/DP-001/visits-first/timeline.csv) · [commands at the sink](../lab/results/DP-001/visits-first/actions.csv). At 3.99 s the second filter has a 22.65 mm internal tip error. Its packet contains no coordinates. At 4.00 s it publishes with a 6.62 mm tip error. These values are for draw zero on the synthetic visit schedule.

![[room-pair-EN.svg]]

*PL-005. The two numbers after the IDs count visits. The wall is at room Y = 10 m. The left projection is oblique and the right grid is metric. Colour distinguishes the devices in A and B. In C the four swatches describe producer status. Current observations form strokes. Predictions can only be previews.*

**Revision.** [First drawing](../lab/history/development/84a-room-plate.patch) and [log](../lab/history/development/84a-room-plate.log). The leader crossed the unit of length. Moved it, made trigger, wall validity and contiguous sequence explicit and [regenerated the plate](../lab/history/development/84b-room-plate.patch). [Final checks](../lab/history/development/84b-room-plate.log) cover all 1,600 packets. The dark preview initially stopped after English when the renderer tried opening HTML inside SVG. Direct SVG navigation rendered all three languages. The last step affects inspection only.

```sh
OT_RUN=PL-local python experiments/paired/cover.py
```

Use `--font-sc` with a local Simplified Chinese font for the third language. No new seed. Source [cover.py](../lab/experiments/paired/cover.py) · [plate files](../lab/results/PL-005/figures) · [[Instrument gallery|Rerun session]].

**Next.** Stop at the same instants in an interactive replay. Compare a room-wide suppression signal with device-specific evidence at the first isolated outage. See [[Two independent outputs]] and [[Radio images]].
