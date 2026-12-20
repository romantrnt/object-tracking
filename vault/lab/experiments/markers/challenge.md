# Can refined image corners carry the shared receiver?

An independent sensor renderer challenges the gains observed for MF-001 before any new error scores are computed. Keep the physical axes, tag family and nominal field of view. Redraw the exposures by inverse sampling (4 × 4 subpixels, midpoint integration) from interpolated rigid poses. Use the alternate trajectory phase of GH-001 and separate random fields. Render only the stereo pair. The original MW series used a 6× forward warp, a different noise model and linearly interpolated corners. No optical pose perturbation or known crop goes into the detector.

## Holdouts and stress cases

Use the same 200 simultaneous capture requests at 25 Hz. Two 60 mm tags with a white margin have IDs 17 and 42. Both are opaque. Retain all missing observations. Begin with plain low-noise conditions and then change illumination, read noise and tone response together. Against this same second baseline change one factor each time. Increase defocus, introduce JPEG compression, expose for 8 ms, delay the right camera 3 ms and retain the unadjusted left clock. The short reference exposure is 1 ms. Also render each device in isolation under the second condition. The common random field does not depend on which devices are present. These cases test the code, not a manufacturer's camera model.

Compare the native reader, the published edge objective adapted to these frames, and the previously frozen module-intensity objective, including recorded wall-clock cost. Use only unambiguous decoded IDs. Retain misses and score stereo pose at the left-camera time. Test a strict counterexample in which a known common room transform or wrong serial binding corrupts otherwise coherent observations. Keep capture geometry, receiver timing and image service cost separate. No physical tracking claim.

## Consequence for the system

Where timing permits, pass decoded optical poses through the same multi-device estimator and field-of-view masks used by the synthetic reference, preserving addressed state and individual loss. Compare the clean observation model against the actual image solutions, with and without the second optical path. Ground truth may determine simulated pixels, scheduled loss and scores. It must not decide which observation the receiver trusts. Synthetic camera processing cannot establish the latency of a future embedded platform.
