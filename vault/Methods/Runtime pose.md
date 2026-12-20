*Interface   /   Validity, tracking and evidence*

# What does a pose call promise?

An application can ask for a pose at a future display time. A runtime can answer using its best prediction. The application still does not know when a photodiode last saw a station. A second query can revise a historical pose using new information.

| Interface | Time and state that reach the caller | What the estimator still needs |
|---|---|---|
| [OpenXR spaces](https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/spaces.adoc#L657-L862) | Requested `XrTime`, target and base space. Position and orientation each have VALID and TRACKED flags. Optional velocity has its own validity. | Capture history, optical recency, uncertainty, dependence and any origin changes. |
| [OpenVR tracked pose](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L357-L369) | A 3×4 transform, velocities, aggregate tracking result, pose validity and device connection. | Component-specific status and source timestamps cannot be recovered from that structure alone. |
| [Absolute pose query](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L2514-L2531) | Prediction horizon relative to the call. Zero requests the current state. | A zero horizon does not certify a new optical fix. |
| [Controller state with pose](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L2669-L2672) | Pose associated with the last controller state update. Deprecated in favour of IVRInput. | A button time, report time and light crossing can differ. |
| [Driver pose](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr_driver.h#L3018-L3034) | Driver-side offset refers to pose time relative to the update call. | It cannot date individual observations used by a fused pose. |

Never read a component whose VALID bit is clear. In OpenXR, inferred or last-known position can stay valid while untracked. Inertially tracked orientation can stay tracked during positional loss. `isActive` for an [action](https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/input.adoc#L1138-L1164) addresses the action source. It supplies no independent optical confidence.

## One inspected path

In the [hardware v1.0.0 archive](https://doi.org/10.5281/zenodo.21538083), `software/steamvr/openvr/mw-openvr.py` calls `getControllerStateWithPose` in the standing frame. Success, controller state and pose validity gate the message. It also drops matrices whose three diagonal entries are exactly one. This heuristic can drop an identity orientation with an otherwise useful translation. The normal WebSocket event includes device ID, type and matrix. Buttons have separate events. The proxy carries neither uncertainty nor the last optical time. The acquisition [JavaScript](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/blob/162d9f7506554e409e2cabe0b2321be80f4fa084/acquisition/autoprobe/js/capture.js) measures elapsed browser time with `performance.now()`.

This source audit describes one published path. The raw rows in [[Stationary returns]] lack a trace of which sensor the runtime accepted. Neither reuse nor independence of inertial samples is established. A native lower-level receiver would need its own clock, decoding and calibration checks in [[Sweep observability]].

## A narrow contract for a new adapter

1. Keep runtime name, physical body ID, reference space and frame revision, transform direction, lever calibration, clock mapping, query time, receipt, computation and display deadline. Use an explicit unknown for any missing capture or optical time.
2. Decode position and orientation separately. A valid orientation alone can rotate a preview. A free-space tip and ray need both components and the correct frame. Blank invalid and off-wall hits. A change of origin ends the current stroke.
3. In the [test policy](../lab/src/opaque.py), require a unique, delivered, aligned observation, active tracking, bounded uncertainty, a checked dependence model and known optical age at most 30 ms before the next release checks. That limit is a test setting. No status bit certifies a 20 mm error bound. An opaque pose with missing provenance is limited to preview in this policy.
4. Keep automatic, independent filter updates for qualified calibrated captures. A separate estimator may use a validated correlation model. Compare [[Dependent estimates]]. To persist a stroke, apply the temporal checks in [[Release rule]] and [[OSC receiver]].

[18 contract cases](../lab/results/opaque/policy.csv) · [unit tests](../lab/tests/test_opaque.py) · [[31 Pose reports]] · [[Packet clocks]]
