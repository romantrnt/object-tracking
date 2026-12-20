*15  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a reader trace a failure without the index?

An earlier count during development found 19 notes and 53 unique links. The first saved [graph inventory](../lab/history/development/graph-before.json) was taken after the geometry chapter and entry 14. It contains 21 notes, 61 distinct undirected note pairs, just 23 pairs outside the two main indexes, and no groups. The observed zoom changed during this period. That saved snapshot was at 0.198 with link distance 250.

I split the measurement models, timing, filter and experiments into independent explanations, and connected the entries directly to the evidence they helped create. The [second inventory](../lab/history/development/graph-middle.json) contains **33 notes and 120 pairs**, of which **94** bypass both original indexes. All 33 are reachable, 205 local file references resolve, 18 embedded assets are used, and no notes are orphaned. Counts exclude attachments and count a reciprocal pair once. The vault keeps growing after this entry.

## Readability test

A private copy opened in the installed Obsidian. The [first layout](../lab/history/development/graph-first.png) showed overlapping journal labels. I shortened the filenames and kept complete entry labels in [[Lab Notebook]]. At scale 0.78 a [positive fade threshold](../lab/history/runs/dev/views/obsidian-dark-graph-fade1.5.png) hid the labels, while [−1](../lab/history/runs/dev/views/obsidian-dark-graph-fade-1.png) kept them legible. Ten groups distinguish the modalities and the kinds of evidence. The graph is force-directed and the positions can change between openings.

The first request to test these thresholds lost the workstation connection before any new files were written. I checked the development index after reconnecting and ran it again. Existing user windows stayed open. The [app log](../lab/history/development/15d-map.log) also confirms that the notebook, [[Packet clocks]] and [[Square root ESKF]] loaded in dark reading mode without unresolved links or math errors on the rendered pages.

```sh
python tools/map_vault.py check
bash tools/check-obsidian.sh dark graph 'Lab Notebook' 'Packet clocks' 'Square root ESKF'
```

[Graph checks](../lab/history/development/15-graph.patch) · [Staged viewer](../lab/history/development/15b-obsidian.patch) · [Connection edit](../lab/history/development/15c-connections.patch) · [Fade test](../lab/history/development/15e-graph-study.patch) · [[Research map]]

**Next.** Compare pixel-level reconstruction with the assumed optical pose quality. A pose that is absent must retain its expected time slot.
