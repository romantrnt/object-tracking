*Comparative design   /   reference frames   ·   [[41 A moving origin]]*

# Whose frame is it?

The room observes the handheld object **H**. This remains the primary design. One optional block **B** worn on the body could measure motion between **B** and **H** during an optical interruption. There is no head-mounted component in this comparison. A short-range optical link would still need a sightline. An electromagnetic link needs a stable local field. Neither follows from an unobstructed radio path.

![[moving-reference.svg]]

*W is the room frame, B the optional worn block and H the handheld object. Moving both B and H preserves their relative pose. In the third path the room also locates B. Schematic, not to scale.*

| Known at one instant | What can be calculated | What is still missing |
|---|---|---|
| $T_{WH}$ | Centre, orientation, tip and ray in the room | A surveyed, finite wall and error bounds |
| $T_{BH}$ only | All six coordinates relative to the block, including displacement | Global pose of the block |
| $R_{WB}$ and $T_{BH}$ | A room direction and a relative vector in room axes | A room origin for the vector |
| $T_{WB}$ and $T_{BH}$ | A second room pose of the object | Aligned clocks, geometry, dependence and uncertainty checks |
| Surveyed wall-to-block relation $T_{SB}$ and $T_{BH}$ | A surface-local ray hit | A transform to the room for absolute XYZ |

## A constraint without a room origin

Write $T_{AB}$ for the map from B coordinates to A, consistent with [[Frames and units]]. A local estimate measures

$$T_{BH}=T_{WB}^{-1}T_{WH}.$$

Left-multiply both world poses by a common transform $G$. The relative observation remains identical. Gravity alone leaves arbitrary common yaw and translation. A body fixed to neither the room nor the wall cannot resolve those directions by taking more relative samples. A pre-gap room estimate provides an initial condition. A surviving [[UWB]] tag adds range constraints. These cases have different information.

$$R_{WH}=R_{WB}R_{BH},\qquad p_{WH}=p_{WB}+R_{WB}p_{BH}.$$

The 180 mm tip contributes $R_{WH}r$. The block's angle error acts on both the reach and the tip. The object’s axial roll can leave a centred ray unchanged while rotating off-axis marks. [[Two motions]] and [[Surface geometry]] isolate those distinctions.

## What a local rotation can do

For body-frame angular rates,
$$R_{BH}^{\mathsf T}\dot R_{BH}=[\omega_H-R_{BH}^{\mathsf T}\omega_B]_{\times}.$$
In a fixed relative orientation, a local measurement constrains a difference of the two gyro biases. A common rate error is hard to separate without a prior or an external attitude. Time-varying rotations can change the observable directions. A calibrated block orientation observed from the room makes a stronger measurement. See [[Window rank]] and [[IMU]].

If the two rotations are separated by $\delta t$, the leading angular error has magnitude approximately $\|\omega_B\|\,|\delta t|$. At 50°/s, 10 ms costs 0.5°, or about 44 mm of transverse error at 5 m. **Timestamp the two factors separately.** This is an illustration at normal incidence. The actual finite wall test uses the current pose. See [[Clock alignment]].

See [[One extra block]] for the paired effects on output and [[Two gyroscopes]] for bias estimation when both room sightlines fail.

## Evidence that sets the comparison

- [Whitmire, Salemi Parizi and Patel, Figs. 17–19](../lab/reading/Aura-2019.md#page-9) report a relative median 7.0 mm raw and 5.5 mm filtered. Electromagnetic orientation was 0.8° median. Their gravity-assisted 0.5° calculation uses optical reference data. Positional subspace selection also used reference information. This rig demonstrates relative sensing at arm’s reach. Its fixture and reported numbers are not settings for this study.
- [Roetenberg, Slycke and Veltink, Table I](../lab/reading/Roetenberg-2007.md#page-6) place the source on the back. Upper-arm abduction yielded 5.0 mm and 2.3° RMS. Walking with the upper-arm sensor yielded 7.9 mm and 3.1°. These are different movements and a different statistic from Aura. See p. 889 on motion within a burst, working range and absent metal.

For any candidate, log field residuals, block pose and object time on one clock. Repeat with moving metal, a loose mount and a shared fabric mask. Estimate group delay by motion frequency. Compare a simpler secondary room view before accepting the extra battery, calibration and two new failure paths. [[Sources]] records the papers and restrictions.

[[Axial roll]] tests a different geometry with a single dipole axis. The distinction between a signed direction and a line affects even a perfectly centred tool. A registered wrist position alone cannot tell which end points at the wall.
