# Figure credits

All four illustrations are geometric examples drawn in [appendix.py](../appendix.py) and rendered by [gallery.py](../gallery.py). The trajectories illustrate a constant translation. The four receivers and triangle are schematic. The primary papers below document the actual apparatus and datasets.

| Image | Work | Primary source context |
|---|---|---|
| [utrack.png](utrack.png) | [Yifeng Cao, Ashutosh Dhekne, Mostafa Ammar. UTrack3D. ACM MobiSys 2024](https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf) | Fig. 10, evaluation apparatus |
| [tracking.png](tracking.png) | Same work | Fig. 12, comparison to optical ground truth |
| [nodes.png](nodes.png) | [Rayan Armani, Christian Holz. Accurately Tracking Relative Positions of Moving Trackers based on UWB Ranging and Inertial Sensing without Anchors](https://arxiv.org/abs/2409.12505) | Fig. 1, moving configurations |
| [mobile.png](mobile.png) | Same work | Fig. 5, instrumented PCB and optical markers |

The first comparison table in the appendix converts centimetres to millimetres from UTrack3D Table 3. The next table compares relative-position RMSE in centimetres from Armani and Holz Table I. The 4,800-point room calculation uses this repository's own Rust implementation.
