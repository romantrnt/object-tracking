*58  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a second session protect the estimate?

**Question.** Can a null feature predict presence in a recording acquired separately? [[Wireless sensing]] distinguishes occupancy and motion. I wanted a still condition and a negative trace before treating either as an outage cue.

**Data check.** The first public listing route returned 404. The [versioned archive](https://data.mendeley.com/public-api/zip/zycty7ksky/download/1) resolved. Verified [the DOI record](https://doi.org/10.17632/zycty7ksky.1), read the included description and compared raw and cleaned rows. They match after dropping one constant zero length field. Host times are strictly ordered. Using a device clock would collapse the entire trace. Ignored receiver and interval identifiers as inputs.

**Test.** `python src/presence.py` then `python src/presence_plot.py`. Seed 12701. Reversed the two complete train/test sessions, held the short empty recording apart. Added a **deliberately invalid operational classifier** with only elapsed seconds, and then rotated its test predictions to check alignment. [Extraction and tests](../lab/history/development/58a-presence.patch) · [Results](../lab/history/development/58a-presence.log) · [Rotations and figure](../lab/history/development/58b-schedule.patch) · [Rotation log](../lab/history/development/58b-schedule.log).

**Observation.** 826/826 scheduled labels from time alone. Channel dynamics score 426/826 three-way, with 87 false occupied seconds among 294 empty. The still-condition response falls from 120/134 to 69/133 when exchanging recordings. [[Presence by the clock]] gives full denominators, unscored time, feature definitions and a [decision ledger](../lab/results/wifi/presence-decisions.csv).

**Change.** Add a time-only control and randomized order to any prospective presence study. The repeated protocol cannot establish a room-independent occupancy trigger. The next test asks a different question. With phase-calibrated receivers at known positions, can CSI localize the scatterer against an independent optical reference?
