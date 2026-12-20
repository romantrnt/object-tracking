*86  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Preserve identities between the file and the screen

**20 December 2026**   ·   [[Two independent outputs]]   ·   [[Device identity]]   ·   [[84 A break in the trace]]

### 01    What survives a restart?

A system restart interrupted the experiment in [[Radio images]]. The [original log](../lab/history/development/SQ-001.log) ends at fold evaluation 149 of 180. Before resuming, verify the model code, library versions, data, folds, clip order, predicted decisions and 17,958 complete rows. The recorded prefix SHA-256 is `df5407f2db9fddf3a234617660960e1ca6bdc40432d3579c67ab2cb6248c38e0`. Rebuild the job list in order. Continue only the 31 missing temporal controls. Keep the original recorded fold totals to millisecond resolution and leave unrecoverable timing subtotals and tuning selections blank.

[Recovery code](../lab/experiments/sequence/resume.py)   ·   [Patch](../lab/history/development/86a-preserve-prefix.patch)   ·   [Continuation log](../lab/history/development/SQ-return.log). A fresh run uses `models.py`. The partial recovery path is for this interrupted run only.

### 02    What if the display assigns poses by list order?

[Open the offline player](../lab/replay/index.html) and select *OT-42 leaves and returns*. At 3.87 s OT-17 remains current. At 3.89 s OT-42 starts its second visit with no available pose. Waiting for reconfirmation avoids connecting two visits with an invented segment. Reverse the roles to check that the ID stays with the device. Then select the deliberate ordering failure. In that synthetic draw each device has **791 wrong current poses out of 791**. A smooth and continuous line can belong to another tool.

The player reads 22,400 original messages across 14 trials at 10 ms intervals from draw zero of DP-001. It retains encoded gzip payloads for byte-for-byte download. The separate reference trajectory scores and illustrates the errors. No scoring pose is passed into the dispatcher. The selected draw is a regression fixture. Use the full paired runs for rates and uncertainty.

`python experiments/paired/web_export.py DP-001 WB-001`   ·   [Source](../lab/experiments/paired/web_export.py)   ·   [Diff](../lab/history/development/86b-packets.patch)   ·   [Export log](../lab/history/development/86b-packets.log)   ·   [Counts by ID](../lab/results/WB-001/replay.csv)   ·   [Checksums](../lab/results/WB-001/manifest.json).

### 03    Verify the actual reader

The first syntax check tried to parse the unsubstituted data slot. Check the JavaScript with a temporary empty object, then test the fully populated page. Chromium opened the file without a network request in English, Russian and Simplified Chinese at 390 and 1,380 CSS pixels. Inspect both themes, step and play, rotate the room, switch language in place, read two visits, download the stream and compare the two displayed packets with it. Inspect eight frames of every trial in the desktop pass. The default download contains 1,600 messages and hashes to `ee24b5da2b661c4dd90753fd7fde53b899924777f2dd84ff8382b23d9e5e5313`. This is a local browser check. Verify the published entry separately.
