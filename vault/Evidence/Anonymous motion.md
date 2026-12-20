*Evidence    /    Wi-Fi    ·    [[Radio images]]    ·    [[Device identity]]    ·    [[100 A direction and a name]]*

# Anonymous motion

A radio link can detect two moving reflectors without knowing which of two tools just entered. Test the most favourable version first. Suppose each link recovers **exact** lengths and Doppler readings for both paths, with the correct length and rate already paired. Keep body clocks and IMU signals perfect.

For transmitter $b$, receiver $r$ and point $p$ moving with velocity $v$,

$$
L=\|p-b\|+\|p-r\|,\quad
f_D=-\lambda^{-1}\left(\frac{p-b}{\|p-b\|}+\frac{p-r}{\|p-r\|}\right)^\top v.
$$

## An entry with two possible assignments

At $t=0$ two unknown visual tracks enter together. Their centre paths in metres are

$$
p_\pm(t)=(5\pm0.30,\;5+0.52\sin(2t),\;1.5+0.12\sin(1.3t)).
$$

Both aim along $+Y$. Acceleration and orientation match exactly. Assign OT-17 to the left or the right trajectory, leaving OT-42 on the other. Each of the two labelled IMU histories stays unchanged. The same is true of every **unordered** path set. The wall coordinates for a given physical ID differ by 600 mm at every sample. This case removes any previous trustworthy position binding and supplies no separately addressed absolute radio observation.

- With a transmitter and three receivers on $x=5$ m, the paths are also identical under reflection even if given names.
- Move the transmitter to the ceiling centre and use eight receivers at the corners of the test layout. The largest distance difference on a link now ranges from 440 to 445 mm across receivers. The sorted path observations still match exactly after swapping IDs. Extra views can resolve two spatial branches while leaving the association unanswered.

[Exact observation pairs](../lab/results/BR-001/anonymous-traces.csv.gz) · [Node coordinates and differences](../lab/results/BR-001/anonymous.csv) · [Equations and tests](../lab/experiments/paired/directions.py). At 5.8 GHz the largest separation of peak frequencies in the spread layout stays under 1 Hz. The counterexample grants perfect resolution. Actual CSI may include extra asymmetries, hardware response, path attenuation and body clutter. This proof covers the specified observation map.

## Compare the experiments

**Widar2.0.** Qian et al. estimate horizontal human position from one link with a three-element receive array. Their video reference assumes a fixed height. Sections 1 and 8 call the 0.75 m result a median, `5.2 calls it an average. Preserve that ambiguity. The more decisive point for [[Two independent outputs]] is [`6, p. 11](../lab/reading/Widar2-2018.md#page-11). The authors detect motion from two people yet report failure of accurate joint localization.

**Widar3.0.** Zheng et al. project velocities onto links, then infer a body-frame power distribution for classifying gestures. The correspondence problem in [`4.3](../lab/reading/Widar3-2019.md#page-5) is related but distinct. Extra links can disambiguate which Doppler peaks describe the same velocity. Our control already grants those associations within each path. Assigning a physical device at entry is an extra constraint.

The study uses a single performer in a 2 m square, six receivers and ground-truth location and orientation in most tests. Figure 13 reports 92.4% across environments and 82.6% across orientation for six gestures. It varies one factor at a time. [[Room transfer]] withholds a site and a person together. The data, task and inputs preclude a ranking by percentage.

**Decision.** Require the encoded observation or another validated physical binding on entry. Do not assign an unmatched reflection to a live ID by order. A coarse, consented signal may still support [[One signal for two tools]]. To estimate an angle from a radio installed on the tool, ask instead about [[Two directions]].
