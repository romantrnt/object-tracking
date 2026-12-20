# Two packets at 3.99 s and the 92-page report

20 December 2026 · [[Lab Notebook]]

[[Device identity]] defines the output. [[Three touches]] identifies the calibration recordings. The original [baseline](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181), the [76-page comparison](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664) and the [numerical archive](https://github.com/romantrnt/object-tracking/tree/bd62a004e52d2f9e13fe5d1e7745581ef6edb8fd) remain available separately. The first 92-page [source](https://github.com/romantrnt/object-tracking/tree/55d8948f153398591bfaacbcddb11201b8139419) and [five deployed files](https://github.com/romantrnt/object-tracking/tree/7cdc6b98a7a55fdeeec5e09bc6e2f9051e69d6ec) use those results. [[Public edition]] maps report pages to the lab.

## Pose messages and drawing segments

Compare the timeline, decoded state and drawing event in the [browser](https://romantrnt.github.io/object-tracking/lab.html?lang=en&trial=visits-first&k=399) or read the [table](https://github.com/romantrnt/object-tracking/blob/55d8948f153398591bfaacbcddb11201b8139419/docs/room_trials.csv) under `step`. The tip errors in this table are scored against synthetic truth.

| Pose time | Physical ID | Visit | Output | Renderer segment | Internal tip error |
|---|---|---|---|---|---|
| 3.99 s | OT-17 | 1 | current | append 2 | 3.46 mm |
| 3.99 s | OT-42 | 2 | unavailable | hold | 22.65 mm |
| 4.00 s | OT-17 | 1 | current | append 2 | 3.55 mm |
| 4.00 s | OT-42 | 2 | current | start 3 | 6.62 mm |

The held message carries no coordinates. Segment numbers count uninterrupted runs in the renderer. The device’s `stroke` field records its own trigger cycle. A renderer that connects both visits introduces a stroke which was never observed. Sorting the two points by X changes ownership at the crossing. The [receiver tests](https://github.com/romantrnt/object-tracking/blob/bd62a004e52d2f9e13fe5d1e7745581ef6edb8fd/vault/lab/experiments/paired/test_wire.py) reject closed visits and misrouted messages. Two input channels can still agree on a wrong binding. See [[Two independent outputs]] and [[Identity loss]].

![[paired-reentry.png]]

*Browser replay of DP-001, visits-first, draw 0 at 3.99 s. The blue OT-17 ray remains visible. OT-42 has returned, but its tip and wall coordinates are still withheld. Advance one 10 ms step to see a new stroke.*

## Registration on measured coordinates

Use [four seats](https://romantrnt.github.io/object-tracking/lab.html?lang=en&points=9-21-28-32&margin=0.25&cone=10#fixture) to register each of 120 measured files. Centroid translation alone would leave rotation untested. The solver fits a proper rotation, then scores sixteen held-out seats. All 4,845 combinations for each of two systems agreed with the reference calculation to within 0.000001 mm in the browser check. Shared measurements make these dependent comparisons. The holder clearance calculation tests nominal geometry. [[Shaft clearance]] lists the physical checks still needed.

## Independent checks

Run these from the research checkout with the laboratory dependencies active. `verify` and the receiver tests only require Python 3.11 or later. `smoke` regenerates the inertial and range noise with root seed 6319.

```sh
cd vault/lab
python3 run.py verify
python3 experiments/paired/test_wire.py
python3 run.py smoke
python3 run.py pair
```

Use the [projection check](https://github.com/romantrnt/object-tracking/blob/55d8948f153398591bfaacbcddb11201b8139419/docs/bounds.md#visits) to match 48 files to 32 tables and 1,249 rows. The measured fixture and simulated device data have different denominators. The [browser test](https://github.com/romantrnt/object-tracking/blob/main/docs/check_replay.cjs) verifies file downloads, device state and registration. After regenerating the reports with the corrected colour scale, a separate clean build reproduced all three PDFs and the replay page byte for byte. The maximum absolute numerical difference in the main page was $8.39 \times 10^{-12}$ or less. All nonnumeric content matched.

## Which files were served on 20 December?

The [Pages build](https://github.com/romantrnt/object-tracking/actions/runs/50651211164) deployed [these five files](https://github.com/romantrnt/object-tracking/tree/8c02a540db06e3e429c2916fcc57d727280e211c) from the [study source](https://github.com/romantrnt/object-tracking/tree/41bc5e1be083bea48205acc8b1382b198aefabbe). A fresh download matched both HTML pages and all three reports byte for byte. The [offline replay](https://github.com/romantrnt/object-tracking/blob/8e9f3cce702dda8b0d731a13ddec7d8470159800/vault/lab/replay/index.html) and the deployed `lab.html` each contain 4,561,840 bytes. Their SHA-256 is `13de2733304ff161a04b31041691c0660dbd7f623a6d244a7e1e13b35e19c266`.

At 3.99 s, switch languages with the flag and advance 10 ms. The two messages above stayed bound to their devices in all six desktop and mobile checks. A clean download of the research branch reproduced the four blackout medians and checked 25,600 status messages against the paired and solo trials.

## Corrections and limits

Two duplicate page identifiers broke navigation during integration. A missing character in the Chinese font subset stopped the gallery build. A colour reset hid the heat scale on page 84 and two adjacent cover links overlapped. After correction, each language has 92 bookmarks and 453 links. The earlier numerical results and seeds were left in place. The first language selector reloaded the page. The live browser test sometimes read the previous document. The simulator and replay now share the same flag button and redraw in place. A first attempt cleared the four selected point labels. The regression test switches through all three languages and compares the raw message, time, camera mode, reference overlay, selected points and numerical fits.

The [[Blackout indicator]] experiment makes an ideal veto available. In that series the nine errors followed optical return. A later guard with exact registration withheld 42,112 of 102,272 present requests. The remaining 60,160 had no observed violations. Shifting the shared survey labels by 30 mm gave 60,154 violations with the same output count. Test [[Check points]] and follow the [[Field protocol]] before interpreting accuracy on hardware. A missing answer still fails a continuous maximum requirement.
