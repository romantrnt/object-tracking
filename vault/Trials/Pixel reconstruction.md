*Trial C   /   OpenCV and MuJoCo   ·   Seed 440719*

# A rigid body belongs in the image equation

The input is a synthetic centroid list sampled every 10 ms for six seconds including the initial frame. [MuJoCo](../lab/results/mujoco/rail.xml) supplies a moving wand. The lens model generates points in pixel space. No raw camera footage, optical detector, motion blur or decoding hardware is involved.

![[centroids.svg]]

*Fig. C1 · Blue detections survive all three tests. Red crosses indicate the opaque screen. Open circles fail the field-of-view or outward-emission test. Right, reserved point residuals from an independent survey of the simulated room.*

A shared 1920 × 1200 lens has $(f_x,f_y)=(1370,1376)$ px, $(c_x,c_y)=(962,594)$ px. True distortion in OpenCV order is $(-0.174,0.045,0.0008,-0.00055,0)$. Fit 26 poses of a 9 × 6 board with 40 mm spacing and 0.12 px coordinate noise. Fix $k_3=0$. Then fit each camera transform with a separate 3D survey of 500 control points, reserving every fourth index. Control coordinates carry 0.2 mm noise, their pixels 0.16 px. The maximum withheld RMS over cameras is 0.362 px. See [[16 LED centroids]] for why N9 needed extra points.

## Retain the measurements until the pose is known

Each visible LED centroid has 0.18 px noise per axis. A screen test, the image rectangle and a radial emission cosine above 0.05 determine its presence. First intersect at least two undistorted rays per label, excluding line systems whose smallest information eigenvalue is at most 0.015. Solve the rigid alignment by SVD with a positive determinant. Reject a pose if fewer than three usable markers remain or the second singular value is at most $10^{-7}$ m².

The other estimator starts there, then minimizes

$$
\sum_{(i,j)\in V}\|z_{ij}-\pi_i(p+Rl_j)\|^2
$$

over a local translation and a right rotation. The derivative is $D\pi_i[I,-R[l_j]_\times]$. Six Gauss–Newton iterations use every visible centroid, including **346 single-ray observations** of LED 3 behind the screen. No temporal prior enters this experiment.

![[pixel-fit.svg]]

*Fig. C2 · Separate P95 scales for two different observables. All 601 slots pass the 20 mm tip test in these six cases. The wall is more sensitive to orientation.*

Behind the screen direct fitting reduces the tip P95 from 3.21 to 1.04 mm. At the wall the same change reduces 67.49 to 21.16 mm. The remaining attitude P95 of 1.46° is mostly roll about the long axis. The pointing-axis error P95 is 0.244°. The distinction follows from [[Frames and units]].

The grip mask hides the axial interval 28–72%. The wrap covers 10–80% and leaves only two reconstructible points. All 601 wrapped slots are explicitly missing. A known map of markers is assumed throughout this comparison. [[Identity loss]] deliberately breaks that assumption.

[Calibration](../lab/results/camera/calibration.npz) · [Centroids and visibility](../lab/results/camera/centroids.npz) · [Lens code](../lab/src/camera.py) · [Pose solver](../lab/src/pixels.py) · [Per-slot comparison](../lab/results/camera/direct-frames.csv) · [Summary](../lab/results/camera/direct.csv) · [Notebook](../lab/notebooks/07-Centroids.ipynb) · [[17 Pixel fit]] · [[IR cameras]]

[[Transfer test]] inserts the resulting poses into the delayed filter and tests reported confidence.


[[Open shutter]] replaces ideal centroids with images, printed codes and finite exposure in a separate experiment.
