*Object Tracking  /  Occlusion*   ·   [[25 Grip sweep]]

# Which end of the object is still visible?

Start with the [interactive grip](../lab/reference/simulator.html?lang=en#grip). A simulated hand covers a band of width 36% around a cylinder, including both edges. Compare the first four labels against all eight. Hold the cameras, survey fit, image noise and rail motion fixed. The 44% test in [[Pixel reconstruction]] is a separate experiment.

![[grip.svg]]

*Fig. G3 · Each point uses the same 601 frames. The four-emitter curve sometimes has three uncovered labels yet fails to initialize on 346 frames. Additional camera, field-of-view and emission conditions remove needed rays.*

| Installed | No pose at any time | Sometimes | All 601 poses | Wall passes, two-stage | Wall passes, direct |
|---|---:|---:|---:|---:|---:|
| 4 | 28 | 18 | 19 | 8,486 | 11,780 |
| 8 | 0 | 0 | 65 | 10,580 | 24,675 |

The first three columns count **grip centres**. The last two count valid wall estimates within 20 mm out of 65 × 601 = 39,065 requested frames. The same poses and pixels recur across centres. These are coverage counts on one simulated motion.

## What the solver changes

At 50% grip, four LEDs leave labels 1, 2 and 4. Eight add labels 5 and 8. Equal weights on triangulated points ignore differences in depth uncertainty. Wall P95 rises from 48.38 to 72.79 mm when the two labels are added. Fitting the original centroids instead gives 28.60 and 23.02 mm. Initialization still requires three usable non-collinear points.

At 69%, all four surviving emitters in the eight-LED design lie within the rear 38% of the body. Projecting this short baseline to the tip and the far wall magnifies angular error. Direct fitting brings P95 down from 192.97 to **85.53 mm**, with 140 of 601 wall passes. All 601 reconstructed tips meet 20 mm. The example separates the two acceptance tests under correct identities. Compare [[Identity loss]].

**Design test.** Preserve axial separation on both sides of the hand, test actual emission cones and log every invisible marker. Challenge the layout with a different grip width and an unseen trajectory before changing the hardware. A hand covering [[Lighthouse]] receivers needs its own model.

[Two-stage fit](../lab/src/grip.py) · [Pixel control](../lab/src/grip_direct.py) · [Masks](../lab/results/abi/grips.csv) · [Initial fits](../lab/results/abi/grip-trace.npz) · [Pixel fits](../lab/results/abi/grip-pixels.npz) · [Table](../lab/results/abi/grip-direct.csv) · [[WASM bench]]
