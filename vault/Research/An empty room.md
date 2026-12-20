*Research   /   [[Passive position]]   /   Experimental controls*

# A coordinate in an empty room

**The four-source power scan returns XY in 2,605 of 2,605 empty seconds.** A maximizer always has a best point when data are available. Before treating it as a position, establish that a target exists and belongs to the requested track. No claim about people or optical blockage follows from winning the spatial search.

![[passive-background.svg]]

*Fig. 1.* A. Keep calibration length constant and score the same 500 future deadlines on a single walk. Five settings shown, full table below. B. Apply the 60 s quiet projector to later quiet packets and force one fix per second. The most frequent false coordinates recur in clusters. Colour shows counts on a logarithmic scale. Both panels derive from [ESPARGOS-0007](https://doi.org/10.18419/DARUS-4973), CC BY 4.0, Euchner, Kellner, Stephan and ten Brink.

## The moving target can help calibrate the room

Use the geometry and full-spectrum method from [[Passive deadlines]]. For all rows fit two dominant modes per transmitter using **60 seconds** and no position input. Evaluate the last 500 complete seconds of the walk. For the last two settings the first minute is unavailable for scoring. Those settings have a real start-up cost.

| Clutter sample | Median | P95 | Maximum |
|---|---:|---:|---:|
| Empty, 30–90 s | 1.248 m | 5.770 m | 7.855 m |
| Empty, 2,990–3,050 s | 1.132 m | 6.034 m | 7.855 m |
| NW–SE, first minute | 0.270 m | 0.689 m | 5.807 m |
| SW–NE, first minute | 0.269 m | 0.664 m | 2.071 m |
| Same walk, first minute | 0.270 m | 0.634 m | 1.187 m |
| Last minute refreshed every 30 s | 0.263 m | 0.609 m | 1.190 m |

The recording clocks put the beginning of the walk **9.39 h** after the empty file began. The NW and SW recordings began about nine and five minutes before the walk. Relative clocks, occupancy, changes to the room and changes to the RF hardware are not independently controlled. The later empty sample is no better than the earlier one. Do not infer a decay constant or attribute the difference solely to a person. A fair follow-up would interleave empty, stationary and moving intervals with repeat calibrations, without moving the arrays.

## Detect a disturbance before solving for XY

Use one-second slots. For each transmitter compare consecutive weighted CSI rows $x$ and $y$ at most 200 ms apart, in the same slot. Take a median within each transmitter, then a median over the four transmitters. The channel-change score

$$
1 - \frac{|x^* y|^2}{(x^*x)(y^*y)}
$$

is insensitive to a common packet phase or overall gain. The residual score divides the energy outside the quiet subspace by the received energy. A third control is within-source RSSI variation. Demand at least one usable pair per source. Train the quiet projector on 30–90 s and set each threshold strictly above its own upper 99th percentile on 120–480 s (358 usable seconds). Score from 500 s until 30 whole seconds before the end. These edges avoid the documented setup activity.

![[passive-empty.svg]]

*Fig. 2.* A. Trailing median over 60 eligible slots, divided by the calibration threshold. Alarms are made on individual scores, before smoothing. B. Trial labels identify different recordings. “Two” requires **both** the current and previous slot to be valid and above threshold. This rule was introduced after seeing isolated alarms.

| Recording | Eligible / total | Marked once | Two in a row | Median XY travel in 1 s |
|---|---:|---:|---:|---:|
| Empty | 2,601 / 2,605 | 26 | 0 | — |
| Standing | 82 / 82 | 1 | 0 | 9 mm |
| SW–NE | 288 / 288 | 151 | 103 | 283 mm |
| NW–SE | 156 / 156 | 110 | 92 | 378 mm |
| Walk | 560 / 560 | 474 | 424 | 415 mm |
| Circle | 99 / 99 | 92 | 87 | 452 mm |
| Robot | 1,288 / 1,290 | 31 | 3 | 31 mm |

The change detector fires in **26** isolated empty seconds. Requiring two in a row removes all 26 in this recording while losing 50 detections on the walk and adding at least one second before an initial trigger. A residual threshold marks **1,215** empty seconds and all 82 standing seconds. RSSI variation marks 34 empty and four standing seconds. A perfect response on one standing file can coexist with poor specificity.

**Speed control.** Estimate a chord between bracketing prism positions at each second boundary, for scoring only. On the same human walk the change test fires in 5/23 seconds with 100–200 mm chords, 88/124 with 200–350 mm and 148/150 above 500 mm. A slow robot carries a foil-covered load. Its geometry, speed and scattering differ. It is therefore an invalid control for identifying a person by RF alone.

**Height control.** Apply the fixed NW projector to the robot circle. 1,289/1,290 one-second slots contain all four sources. The unmodified −0.50 m human plane gives median / P95 of 0.264 / 4.082 m. Supplying −1.40 m from the robot's first reference height rounded to a decimetre gives 0.263 / 4.085 m. This last setting deliberately uses a reference input. Neither test replicates the paper's robot random-walk split.

**Implication for the interaction.** Use disturbances as a research diagnostic only. A quiet room can yield repeated positions. A stationary person can escape the motion detector. Tested one-second decisions have no demonstrated timing relationship to [[Blackout indicator|optical confidence at re-entry]]. There is no basis for adjusting the tool pose or withholding strokes from these recordings.

[Empty packets](../lab/results/passive/empty-packets.csv) · [Drift controls](../lab/results/passive/background.csv) · [Time bases](../lab/results/passive/starts.json) · [Training intervals](../lab/results/passive/background-spans.csv) · [Per-second solutions](../lab/results/passive/background-tracks.csv) · [All alarm decisions](../lab/results/passive/quiet-slots.csv) · [Counts](../lab/results/passive/quiet.csv) · [Persistence](../lab/results/passive/persistence.csv) · [Travel controls](../lab/results/passive/speed.csv) · [Robot](../lab/results/passive/robot-circle.csv) · [[61 A point without a target]]

Recalculate in [34-Empty](../lab/notebooks/34-Empty.ipynb). See [[Instrument gallery|the running application]].
