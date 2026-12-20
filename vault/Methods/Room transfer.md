*Signals    /    ESP-Fi HAR    /    Public measurements*

# A familiar room is a strong cue

[[Device-free motion]] uses one office. A second dataset supplies four sites with repeat trials by eight participant IDs. We removed four duplicate-bearing records before any split and kept the numeric labels because of the [[51 Which movement|conflicting action key]].

![[air-trials.svg]]

*Figure 2. Left, equal weight for each site–participant cell. Bars span the middle 95% of 10,000 crossed resamples, keeping the fitted predictions fixed. Right, each hollow circle is a held-out cell of 68–70 trials, with a small vertical offset for visibility. Diamonds are equal-person means. The dotted line gives 1/7.*

| Held out | Folds | Static channel | Dynamics | Correct using dynamics |
| --- | ---: | ---: | ---: | ---: |
| Repetition indices | 5 | 72.58% | 80.46% | 1,799 / 2,236 |
| Participant | 8 | 16.64% | 56.40% | 1,261 / 2,236 |
| Site | 4 | 15.97% | 51.74% | 1,157 / 2,236 |
| Both | 32 | 14.09% | 47.63% | 1,065 / 2,236 |

Table percentages weight each record once. A fold in the last row trains on three sites and seven people, excluding **all** records from the test site or the test person. The test set contains their intersection. Each eligible record is scored exactly once per split and method. Folds overlap in training data. The joint fold ranges from 20.0% to 74.3% with dynamics. Cell resampling describes sensitivity to the four observed sites and eight people. It does not estimate performance in a population of buildings.

## Which information transfers?

The mean-channel comparator uses a scalar gain and mean normalized amplitudes. A moving person can affect these means. Strong results on repeated trials may also reflect geometry or session structure. No baseline here can separate those causes. Dynamic features describe gain changes, temporal differences over 1, 4, 16 and 64 packets, spectral bands in cycles per clip and the five largest normalized eigenvalues of the centered channel matrix. No IDs or trial numbers enter either model. Both use 128 extremely randomized trees, balanced classes and the same seed.

A difference of 750 correct classifications under joint exclusion is material. It still leaves 1,171 errors. These seven labels have no rest class and say nothing about motion-free false positives, optical visibility, 3D position or pointing direction. ESP32-C3 and the earlier S3 corpus have distinct processing and tasks. Comparing the two table percentages would confound all of those differences.

[[53 Held-out rooms]] links the per-trial scores, full configuration and code. [[Sources#Device-free radio · packet and trial evidence|Data and licence]] explain which components can be reused.

[[Local radio calibration]] audits the matrix against raw packets and repeats the joint holdout after removing repeated suffixes.

[Recompute the crossed intervals](../lab/notebooks/30-Transfer.ipynb) for separate site, person and joint holdouts.

[[83 One collection, several metrics]] repeats the test on a common clean prefix, including a separate temporal classifier, an early prefix and a refitted packet-order control.

[[Packet order]] closes the shared-prefix experiment. Its 741-row tree score is distinct from the earlier full-matrix table above.
