*11  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the IMU agree with a rigid-body solver?

**Decision.** Build two new MuJoCo Studio fixtures. Prescribing the centre by hand would make the attitude and inertia checks circular. Instead a torsion spring rotates a 220 g body and a second scene adds a spring carriage. Use 1 ms RK4 integration. Sensors are evaluated with `mj_forward` at each state before stepping. The fixtures are simulated, including the rangefinder.

![[studio-pivot.png]]

*Screen 3 · MuJoCo Studio 4.2.0 running [pivot.xml](../lab/results/mujoco/pivot.xml). The right inspector displays sensor channels. The cylinder's far end is fixed to the shaft. [[Instrument gallery]] has the launch commands.*

| Output over 6 s | Fixed tip | Moving carriage |
|---|---:|---:|
| Centre travel | 0.457 m | 4.725 m |
| Peak centre speed | 0.140 m/s | 1.275 m/s |
| Tip excursion from start | <10⁻⁹ mm | 1,281.80 mm |
| Wall X span | 2.368 m | 2.095 m |

Each MJCF supplies 11 sensors. The peak discrepancy between the finite difference of world velocity and the gravity-corrected acceleration is below $3.5\times10^{-6}$ m/s². The rangefinder agrees with the analytical wall intersection within $3\times10^{-15}$ m. The pivot tip's gravity-corrected acceleration vanishes while the centre accelerates.

**Limitation.** Both fixtures have fixed height and yaw-only attitude. They do not identify all components of a free 3D pivot calibration. The screen is translucent in the viewer for orientation and opaque in the separate optical calculation. The 1 kHz data are noise-free.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/physics.py
node tools/studio.cjs
```

[Code](../lab/history/development/11-mechanics.patch) · [Physics log](../lab/history/development/11-mechanics.log) · [Viewer log](../lab/history/development/11-studio.log) · [Pivot data](../lab/results/mujoco/pivot.csv) · [Carriage data](../lab/results/mujoco/rail.csv) · [Checks](../lab/results/mujoco/checks.json)

[[IMU]] derives the lever-arm check. The carriage also supplies eight target locations for [[IR cameras]].

**Next.** Use the simulator outputs in the filter and optical pipeline. Give each experiment a Rerun timeline with spatial and temporal views.
