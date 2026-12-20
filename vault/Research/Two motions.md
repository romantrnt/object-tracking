*Observability   /   Exact construction   ·   [[32 Opposite turns]]*

# One sensor history, two wall hits

With one range tag and an uncertain gyro bias, two physically possible motions can report **identical data** throughout a blackout. Their tips can be just 9.08 mm apart while their wall hits differ by **174.55 mm**. An algorithm that sees only this history must give the same answer in both worlds, or withhold it. At least one wall error is then 87.275 mm or greater if it emits a single point. See [[Axial roll]] for another ambiguity where the relevant bound is half a diameter.

![[same-history.svg]]

*Fig. A1 · Time runs from the last shared pose to 2 s. The two yaw rates are ±0.5°/s. A 5 m gap separates the tag from the plane. The right panel is logarithmic. The 20 mm absolute target and the exploratory 50 mm wall tolerance refer to different outputs.*

## A rigid, admissible construction

Place a horizontal carriage at $s(t)=(4.5+0.5t,5,1.5)$ m. Its yaw axis carries the single [[UWB]] tag. For either sign choose $R_\pm(t)=R_z(\pm\Omega t)$ and a constant body arm $r=(0,-0.08,0)$ m from the [[IMU]] to the tag. The centre and tip follow

$$
p_\pm=s-R_\pm r,\qquad P_\pm=p_\pm+R_\pm(0,0.18,0)^T.
$$

Every anchor measures $\|s-a_i\|$. Differentiating twice gives $\ddot p=R\Omega^2r$ since $r$ is horizontal. Both accelerometers read $\Omega^2r-g$ in body axes because the turn is about world gravity. The two raw turn rates differ. With constant gyro biases $b_{g,\pm}=\mp\Omega e_z$ the reported rates both vanish. This is exact in continuous time. It holds at any common sample schedule. Equal noise laws produce identical observation distributions.

The two starts share position and attitude. **They require different gyro biases and, with this arm, different initial centre velocities.** The initial velocity separation is $2\Omega\|r\|=1.3963$ mm/s. The construction is excluded by exactly known velocity and lever in this instance, or by a sufficiently tight independent bias estimate. At zero tag offset the initial velocities also agree. Neither case sets the likelihood of drift in real hardware.

For a wall at $Y=10$ m, the horizontal hits are $s_x\mp5\tan(\Omega t)$. In metres, the distances from the midpoint of the two candidate locations are

$$
B_p=0.08|\sin\Omega t|,\quad B_P=0.26|\sin\Omega t|,\quad B_W=5|\tan\Omega t|.
$$

The triangle inequality gives a separate worst-case lower bound for each point. At 3°/s for 2 s, $B_P=27.18$ mm. An unbounded plane would give meaningless extreme results near a parallel ray. The [108-case sweep](../lab/results/ambiguity/bounds.csv) checks every endpoint against the finite wall in [[Frames and units]]. The axial roll convention remains important even though coaxial roll leaves these points unchanged.

## Mechanical cross-check

The [MuJoCo scene](../lab/results/mujoco/balance.xml) balances 150 g centred 80 mm ahead of the tag with 120 g 100 mm behind it. A 245 g rigid carriage supports the frictionless yaw joint. The IMU marks the instrument point, distinct from the balanced fixture's centre of mass. The two keyframes impart 0.5 m/s along X and opposite turn rates. Use only the first 2 s on the rail. The default Studio state is at rest. The script explicitly resets to each keyframe. The bias is then added in software, and only the tag site is used for ranges.

For both 2,001-sample traces, direct MuJoCo accelerometer, gyroscope and site readings and the rangefinder intersection match the analytic equations to within $6\times10^{-14}$ in their SI units. This verifies kinematics in an ideal model. Use [17-Ambiguity](../lab/notebooks/17-Ambiguity.ipynb) to differentiate the motion in SymPy. Scrub [twins.rrd](../lab/results/rerun/twins.rrd) to 2 s for the split.

[Derivation and fixture](../lab/src/twins.py) · [Two continuous motions](../lab/results/ambiguity/continuous.npz) · [Independent mechanics](../lab/results/ambiguity/mechanical.npz) · [Errors and conditions](../lab/results/ambiguity/check.json) · [[Window rank]] · [[Room and rays]]
