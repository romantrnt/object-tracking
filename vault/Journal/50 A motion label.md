*50  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a radio link tell us when optical tracking will fail?

**Question · extension on public measurements**  An instrumented radio tag supplies a range or a phase in [[Phase continuity]]. A device-free link measures changes in the propagation channel. Before using those changes for any decision, test the much narrower claim that they distinguish moving people from the recorded empty room.

**Input**  [[Sources#Device-free radio · packet and trial evidence|Strohmayer and Kampel]] supply 44 packet logs at nominal 100 Hz. LB and LP cover one corridor. NB and NP cross four brick walls in the same office. B denotes biquad and P denotes PIFA with reflector. For each link there is one empty file, five walking files and five walking with arm motion. There is no still occupant, marker position or optical-loss flag. All XYZ fields read zero.

**Why return to packets?**  The paper counts 1,806 spectrograms after trimming and filtering. This archive holds 1,822 PNGs and [1,818 headerless label rows](../lab/results/wifi/original-labels.csv). Image 102 exists without a matching label in each of the four groups. Empty packet spans are 606–610 s against the text's five minutes. The exact trimming steps are uncertain. The public loader pairs offsets `2i` and `2i−1`. Here the 52 LLTF bins 6–31 and 33–58 use adjacent bytes `2i` and `2i+1` under the chip documentation. Absolute value removes component order. We do not infer which private preprocessing produced a paper score.

**Execution**  [Source](../lab/src/wifi.py) · [tests](../lab/tests/test_wifi.py) · [packet inventory](../lab/results/wifi/records.csv) · [window table](../lab/results/wifi/features.csv) · [settings and hash](../lab/results/wifi/acquisition.json). Deterministic, no random seed. Run inside the study environment with `pytest -q tests/test_wifi.py && python src/wifi.py`.

1. The first paper highlight had an [ambiguous match](../lab/history/development/50a-wifi-reading.log). A more specific [selector](../lab/history/development/50c-wifi-annotation.patch) passed [verification](../lab/history/development/50c-wifi-annotation.log).
2. [Timestamp failure](../lab/history/development/50b-wifi-windows.log) · [first decoder](../lab/history/development/50b-wifi-windows.patch). Three sign crossings had ordinary packet spacing after adding a single 32-bit modulus to a large negative increment. [Unwrapping](../lab/history/development/50d-wifi-rollover.patch) kept all other discontinuity checks and exposed [payload length mismatches](../lab/history/development/50d-wifi-rollover.log).
3. [Length check](../lab/history/development/50e-wifi-length.patch) hit a [read-only pandas mask](../lab/history/development/50e-wifi-length.log). [Allocated mask](../lab/history/development/50f-wifi-packets.patch) · [two tests and pass](../lab/history/development/50f-wifi-packets.log).

**Result**  Of 737,281 packets, four had short payloads and nine had zero LLTF energy. The remaining 737,268 give 7,535 usable one-second windows out of 7,543 complete slots. Non-overlapping 250 ms, 1 s and 4 s windows need 80% of nominal packets and no gap above 125 ms, including the edges. A final nominal packet period is allowed at the end of each file. Missing windows stay in the ledger.

**Next**  Freeze decision levels on an early portion of the recording, then score later periods across link changes. Separately audit labels before testing new rooms and people.
