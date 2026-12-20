*External measurements  /  UTIL v1.0   ·   [[Sources]]   ·   [[37 Signed differences]]*

# Which path was late?

When an obstacle lengthens path 1, the measured difference $d_2-d_1$ falls. In six static metal tests the median of the six medians was **−271.7 mm** when blocking anchor 1 to tag. Moving metal between anchors gave **+18.6 mm**. A delay on a synchronization link can also affect a difference. The placement and direction of a link belong in the measurement model.

![[difference-sign.svg]]

*Left. The points summarize the six run medians per material and placement. Lines span their full range. Right. Median of three per-flight P95 absolute **range-difference** residuals. Mode 2 uses a fixed ring, mode 3 an irregular schedule. Trial 7 has no mode 3 control and is omitted here. [Static records](../lab/results/tdoa/static.csv) · [Both orders](../lab/results/tdoa/directions.csv) · [Flights](../lab/results/tdoa/flights.csv).*

## Reconstruct the sensing point

Let $s(t)=p(t)+R(t)r$ and $a_i$ be the surveyed position of anchor $i$. Use the measurement in metres as stored, after the dataset's synchronization and conversion.

$$e_{ij}=z_{ij}-\left(\lVert s-a_j\rVert-\lVert s-a_i\rVert\right).$$

- The flight script gives $r=(-12.45,1.27,90.80)$ mm in the body. Rotate it with each unit quaternion in $x,y,z,w$ order. Interpolate the resulting tag position between onboard Vicon records. Exclude gaps above 20 ms and out-of-span samples.
- Table 3 in the annotated preprint (p. 8) and the CSV conversion disagree on units. The decoder and conversion script in [[Sources]] give **seconds**. Median frame separation is about 4.96 ms. Vicon was received onboard and also controlled the flight. Acquisition time at the optical cameras is unavailable from this column.
- Across the common interpolation support, take each flight's 95th percentile of the absolute change in predicted difference, then the median over flights. Rounding $r$ to whole mm changes it by 0.84 mm, omitting $r$ by 64.82 mm, shifting the query by +11 ms by 12.20 mm. The shift is a sensitivity test. [Alignment table](../lab/results/tdoa/alignment.csv).

Of **1,772,299** differences in the 39 constellation 4 flights, 1,760,809 have an admissible reference and 11,490 have none. Eight surveyed UWB anchors surround the flight area. The time axis is onboard time. The 97 static tests supply a separate fixture with independent sample streams in each column.

![[difference-flight.svg]]

*Trial 6, mode 2, trajectory 1. Half-second medians are clipped at ±700 mm for colour only. Dark cells have no eligible sample. The right panel overlays available pairs of tag positions from [[Closure test]]. [Full resolution samples](../lab/DATA.md#util) · [Rerun](../lab/DATA.md#util) · [Notebook](../lab/notebooks/23-Flight.ipynb).*

The median P95 in mode 2 changes from **261 mm** under the baseline to **1,536 mm** with metal. The two moving trials use a person and a metal obstacle. Radio errors in fabric around a hand remain open. Even when the receiver remains busy, an edge can disappear for 9.64 s. See [pair counts](../lab/results/tdoa/pairs.csv) and [[Radio quality]] for a distinct ranging technology.
