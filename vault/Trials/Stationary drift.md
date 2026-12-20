*INERTIAL   /   AV-001 + BA-001   /   Measured rates, computed displacement*

# How long does a calibration last?

At rest the instrument does not go anywhere. Its computed position can. Keep the same measured rates and change how much information the calculation has about the preceding stationary period.

![[stationary-drift.svg]]

*Left, cumulative fraction of later windows. Right, nearest-rank P95 of peak displacement. The red rule is 20 mm. No corrective observations arrive inside an interval.*

| Reference used for the six channels | 2 s P50, mm | P95 | Largest | Windows over 20 mm | End rotation P95 |
|---|---:|---:|---:|---:|---:|
| First 2,000 samples only | 62.36 | 146.33 | 223.25 | 3,198 | 0.1532° |
| Mean of the 800 early means | 37.34 | 118.13 | 200.30 | 3,140 | 0.1394° |
| Linear fit to preceding temperature | 25.84 | 41.45 | 53.66 | 2,793 | 0.0440° |
| Latest 2,000 known still samples | 4.49 | 8.30 | 15.09 | 0 | 0.0228° |

The [TUM VI stationary sequence](https://cvg.cit.tum.de/tumvi/imu_static/) from Schubert et al. contains 79,964,381 samples. Each complete block of 20,000 supplies a mean over the first 2,000 samples and a later test starting at the next sample. The first 800 blocks set the calibration, leaving 3,198 for scoring. Of these, 116 have preceding mean temperatures outside the fitting range of 30.94–39.03 °C. Windows from a single long recording share thermal history. A count of windows is not a count of independent instruments.

The first mean fixes the axes. For each trial subtract the selected six-channel reference, restore upward specific force $g e_z$, rotate at the midpoint of each sample, subtract gravity and integrate twice in [[Frames and units]]. Split a sample at an exact reporting horizon. Each interval starts from zero position and velocity and exact orientation. The offset absorbs gravity and mounting in this single orientation. Reusing that offset after turning the instrument would confound tilt with acceleration.

**What changes in the experiment.** The local mean assumes that the instrument was still for about ten seconds immediately beforehand. A filter running during drawing cannot infer this condition from low acceleration alone. Even constant velocity can give the same specific force as rest. Log stillness, remount, temperature and timestamp history in [[Field protocol]]. Keep the dynamic outage results in [[Delayed fusion]] separate.

## Compare the noise scales

![[stationary-noise.svg]]

*Grey bands show the fitting intervals. For averaging time $\tau$, fit $N/\sqrt{\tau}$ over 0.02–1 s and $K\sqrt{\tau/3}$ over 1,000–6,000 s. Use the three axes for the first fit and for acceleration, and gyro Y and Z for long intervals as in Fig. 5. The log fit has 17 and 12 equally weighted points after averaging axis deviations. At 6,000 s there are few independent spans despite millions of overlapping differences.*

| Term | Schubert et al. | From this record | Tracking configuration | [[Square root ESKF]] |
|---|---:|---:|---:|---:|
| Acceleration $N$, m/s²/√Hz | 1.40e−3 | 1.3432e−3 | 2.8e−3 | 6.0e−3 |
| Gyro $N$, rad/s/√Hz | 8.00e−5 | 8.0480e−5 | 1.6e−4 | 6.0e−4 |
| Acceleration $K$, m/s³/√Hz | 8.60e−5 | 8.6121e−5 | 8.6e−4 | 4.0e−3 |
| Gyro $K$, rad/s²/√Hz | 2.20e−6 | 2.1909e−6 | 2.2e−5 | 5.0e−4 |

Tracking configuration means the TUM VI calibration settings. The last column converts the synthetic 100 Hz sample standard deviations by multiplying by $\sqrt{\Delta t}$ and retains the bias diffusion densities. Free slopes for short windows are −0.475 and −0.490. Long windows give +0.812 and +0.733, far from the imposed +0.5. With gyro X included the fitted $K$ is 2.226e−6. Possible low-frequency drift deserves a temperature and remount experiment. These fits alone cannot select the process covariance for a moving tool.

[Recording and units](../lab/results/AV-001/setup.json) · [Prefix check](../lab/results/AV-001/reference.csv) · [Segment temperatures](../lab/results/AV-001/segments.csv) · [All fits](../lab/results/AV-001/fit.csv) · [Test code](../lab/results/BA-001/static_coast.py) · [[101 A quiet instrument|Run log]] · [[Sources|Data and paper]]

*Derived from D. Schubert, T. Goll, N. Demmel, V. Usenko, J. Stückler and D. Cremers, The TUM VI Benchmark for Evaluating Visual-Inertial Odometry, IROS 2018. Rates regrouped, fitted and integrated here under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*
