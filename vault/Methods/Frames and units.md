*Kinematics   /   Shared notation*

# Which point was measured?

The room is right handed, in metres, with gravity $g=(0,0,-9.80665)^T$ m/s². Orient the object along body $+Y$. Define the centre IMU at $p$, the working tip at $P$ and the radio tag at $s$.

$$
P=p+R(0,0.18,0)^T,\qquad s=p+R(0,-0.08,0)^T.
$$

$R$ maps **body to world**. A body-local attitude error multiplies it on the right. Translation, velocity and gravity are stored in world axes. The body axes carry measured specific force and turn rate.

| File | Orientation | Time | Primary position |
|---|---|---|---|
| [Browser export](../lab/results/browser/installed-blackout.csv) | yaw, pitch, roll in rad | ms | tip |
| [Navigation packets](../lab/results/raw/chain_sensors.npz) | xyzw, scalar last | ms | IMU centre |
| [MuJoCo fixture](../lab/results/mujoco/rail.csv) | wxyz, scalar first | s | separate named sites |
| [Field schema](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/observations.csv) | xyzw | ns | tip and wall hit |

Render a body from browser angles with $R_z(-\psi)R_x(\theta)R_y(\phi)$. Positive demo yaw points towards positive X. For the navigation path the intrinsic ZXY rotation uses its own signed coefficients. Use the saved matrix as the authority. Normalize quaternions, compare $q$ with $-q$ as the same rotation, and refuse a zero norm.

![[wand.svg]]

*Fig. F1 · The rail fixture. The end view preserves azimuth and the long view shows which half of the cylinder carries each label. Red marks show a 36% grip centred at 69%. Axial coordinates are in mm. The emitting and receiving arrays belong to separate experiments.*

[[Grip coverage]] measures what that mask removes. [[Pivot fit]] tests whether the lever can be recovered after mounting. The three-ring receiver array in [[Sweep observability]] is an alternative layout.

## Forward ray, finite wall

Set $d=R(0,1,0)^T$, $\lambda=(10-P_y)/d_y$. A valid hit needs $d_y>0$, $\lambda>0$, and $(P_x+\lambda d_x,P_z+\lambda d_z)$ within $[0,10]\times[0,3]$. Those coordinates are metres along the wall. Pixel coordinates in [[IR cameras]] have a different convention.

The original Rust numeric diagnostic continues the plane. The navigation scorer checks a bounded forward hit. For the accepted baseline runs all intersections exist. Treat invalid hits explicitly in new routes. Never clamp an off-wall hit to an edge to preserve continuity.

For a direction approximately normal to the wall, an angle error $\delta\theta$ moves the spot by approximately $L\delta\theta$ at distance $L$. At 5 m, 0.25° means 21.8 mm. Roll around the ray does not move an ideal coaxial hit. It can change marker visibility.

[Frame code](../lab/src/common.py) · [[IMU]] · [[UWB]] · [[Delayed fusion]]

In [[Two motions]] the tag is a mechanical pivot and the point $p$ is the IMU. Balancing the fixture shifts its centre of mass to the tag.

[[Moving reference]] adds a body-relative frame. A vector rotated into room axes still needs a room origin before it becomes a position.

The beam and body can have different rotational symmetries. [[Axial roll]] gives the shift caused by an offset tip and a canted ray, including when the hit leaves the wall.
