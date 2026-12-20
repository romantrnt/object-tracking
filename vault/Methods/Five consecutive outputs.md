*Control   /   [[Blackout indicator]]   /   [[64 Five good answers]]*

# Five good answers in a row

A consumer can know its first returned pose. The first time that five consecutive **accurate** poses have arrived needs ground truth. Use it as a retrospective score only. Both quantities count from the first unblocked simulated capture opportunity. The fifth tick is at least 40 ms later than the first. No attempt is made to infer contact from radio motion.

## An apparent recovery can fail

With optical age ≤80 ms and a tip RMS estimate ≤20 mm, the simulated receiver requests 415 outputs at 10 ms intervals per draw after startup. A correct output passes the centre and tip limits of 20 mm and the separate 50 mm forecast test, 30 ms ahead. A missing request breaks the streak. The columns below are in milliseconds. Each case has 32 noise draws and one transport schedule. All 32 reach a streak before 4.2 s.

| Motion and range treatment | First | Fifth P50 | Fifth P95 | Worst fifth | Draws with later errors | Later errors |
| --- | ---:| ---:| ---:| ---:| ---:| ---:|
| Original, +450 mm | 10 | 70 | 110 | 130 | 0 | 0 |
| Original, gated | 10 | 50 | 50 | 50 | 0 | 0 |
| Fast, +450 mm | 50 | 180 | 270 | 310 | 1 | 1 |
| Fast, gated | 50 | 90 | 90 | 110 | 0 | 0 |
| Slow, +450 mm | 30 | 130 | 160 | 160 | 16 | 43 |
| Slow, gated | 30 | 70 | 70 | 70 | 0 | 0 |

In the slow case all 32 wall forecasts fail at +30 ms while all centres and tips pass. By +160 ms every draw has produced five consecutive correct poses. At +180 ms two tips miss. At +330 ms twelve tips and nine centres miss, with all wall forecasts now inside the proposed limit. Count a request once if it fails more than one test. The 43 later failures all remain after a 90 ms hold. In this model a range innovation check gives materially better behaviour. [[Positive range mixture]] and [[Square root ESKF]] explain why it need not work for every bias.

The slow case covers 580 ms after reopening, the fast case 690 ms and the original 700 ms. Rates across different follow-up horizons are not exchangeable. Neither a quiet interval nor this retrospective pass supplies a live safety signal. An independent reference is still needed to measure actual recovery.

[Independent traces](../lab/results/wifi/return-cue.npz) · [5,760 draws and policies](../lab/results/wifi/confirmed.csv) · [Summary](../lab/results/wifi/streak.csv) · [Code](../lab/src/confirmed.py) · [Separate implementation](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/reentry.py).

**Recheck.** [Notebook 36](../lab/notebooks/36-Confirmed.ipynb) plots every request after the screen clears. [[68 One sample later]] counts the remaining opportunities for error.
