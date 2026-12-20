*89  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Hold out a room and a person

**20 December 2026**    ·    [[83 One collection, several metrics]]    ·    [[86 Read the wire]]    ·    [[Packet order]]

### 01    Finish the interrupted evaluation

The [continuation ledger](../lab/results/SQ-001/continuation.json) records the original 945,074 bytes. [Last 31 evaluations](../lab/history/development/SQ-return.log) · [finish marker](../lab/results/SQ-001/finished.json) · [manifest](../lab/results/SQ-001/manifest.json). The restored rows contain the full decisions, including the negative control. Timing subtotals and selected regularization values from the interrupted prefix cannot be reconstructed. No missing values were filled with averages.

### 02    Try to disprove the summary

Write a second reader using only the standard library. Rebuild the excluded indices and training sizes from original site and participant numbers, compare the held-out tree predictions one by one, recalculate correctness and matched changes, and re-hash the prefix. All 20,124 decisions and 180 fold counts agree. Removing one site at a time from the fixed paired summary keeps the 741-packet advantage over trees between 3.77 and 7.76 percentage points. The full crossed bootstrap still includes zero. These two sensitivity checks have different definitions.

`python experiments/sequence/verify.py runs/SQ-001`   ·   [Source](../lab/experiments/sequence/verify.py)   ·   [Change](../lab/history/development/89a-verify.patch)   ·   [Log](../lab/history/development/89a-verify.log)

### 03    Decision

Packet order mattered in every held cell. Faster early identification did not materialize on this split. A full movement label remains unsuitable for deciding whether either tool is blocked. Keep the independent [[One signal for two tools|oracle test]] and the real [[An empty room|empty-room observations]] separate. [Scoring matrix](../lab/results/SQ-001/scores.csv) · [paired controls](../lab/results/SQ-001/pairs.csv) · [timing](../lab/results/SQ-001/cost.csv) · [plot script](../lab/experiments/metrology/plates.py).
