# Does order survive a move?

The source matrix has 950 packets. Some suffixes repeat raw receiver times. Consume the same common 741-sample clean prefix and the same 2,236 distinct trials as the fixed-duration comparison. The shortest prefix has already been inspected. This is an exploratory challenge to the tree baseline. The class numbers are retained because two descriptions of the class mapping disagree.

## Design before reading the new scores

1. Hold out the complete site and participant using all 32 intersections. Train on neither the held site nor the held participant. Repetition-only scores measure performance in known conditions.
2. Compare extremely randomized trees over the same 80 dynamic features against aeon's multivariate MiniRocket with training-only quantiles and ridge readout. Set the transform request to 10,000 features, seed 12701. Independently verify the earlier long-window decisions. Fit every transformation inside its fold.
3. For MiniRocket use the authors' per-clip normalization over the entire **available** packet by subcarrier matrix. Use every amplitude channel, with no label, identifier, absolute time, per-session calibration or room statistics as predictors. Evaluate the first 100 packets as a separate early decision, then all 741. These windows start at clip boundaries. They say nothing about continuously detecting an onset.
4. Shuffle the order of packet rows by an independent, fixed permutation within each complete prefix. All 52 values stay together. Refit on shuffled training clips and score shuffled test clips. This preserves unordered joint amplitude samples and destroys within-clip timing, on average. Clock, subject, clip-length and split stay fixed. A permutation is a sensitivity control, not a realistic room model.
5. Repeat the complete split for each method, count all errors, compute equal-cell differences and crossed site/participant bootstrap sensitivity on fixed outputs. Use the same resampled cells for both methods. Report per-cell tails, macro recall and paired changes. Test a no-signal alternative using the same folds with permuted training labels. Do not select the winner on held trials for another claim.

This uses CC BY 4.0 ESP-Fi records and a maintained library. It does not reproduce the authors' neural benchmark. Seven movement classes cannot determine room occupancy, optical availability, the identity of an instrument or a wall point. Read the raw clock audit and evidence ledger before drawing operational conclusions.
