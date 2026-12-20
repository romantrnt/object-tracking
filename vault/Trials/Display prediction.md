*Object Tracking  /  Light time*   ·   [[27 Drawing test]]

# A smoother trace can be farther away

The wall is evaluated at the instant the light should arrive. This study assumes 30 ms from publication to light. It does not estimate physical display lag. [[Delayed fusion]] measures the median of per-run **maxima** during a gap. Here the objective is per-run **P95** and the RMS of spatial second differences at 10 ms spacing.

## Recreate the drawing surface

The [source drawing example](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/app.js) filters points in normalized display coordinates. Write $s$ for the slider divided by 100 and $\alpha(f)=2\pi f\Delta t/(1+2\pi f\Delta t)$. Estimate a velocity by filtering first differences at 1 Hz. For $s>0$ the position cutoff in Hz is

$$
f=0.6+17(1-s)^3+3(1-s)\|\hat v\|.
$$

At $s=0$ the page bypasses the filter. A tiny positive setting can therefore cause a discontinuity. The rule is related to [One Euro filtering](https://gery.casiez.net/1euro/). [Browser measurements](../lab/results/output/pad.json) include the unmodified example at 0, 25, 58, 85 and 100%. [Numerical validation](../lab/results/output/display-check.json) checks all control points. The actual output segmentation is described in [[OSC receiver]].

## A causal alternative

1. Compare holding the wall, the model forecast, a local quadratic on model forecasts and a local quadratic on observed wall hits. Windows take 5, 7, 9, 11, 13, 15, 17 or 21 samples.
2. Fit the two coordinates separately. The model forecast already advances 30 ms, so evaluate its fit at the latest sample. For past hits, evaluate the quadratic three samples beyond the latest hit. No future observations enter either estimate.
3. Use visible draws 0–15 to select the lowest median RMS second difference subject to median P95 no worse than model prediction. The choice is **17 past hits**, covering 160 ms. Hold this choice for the remaining draws.
4. Score 371 samples per visible trajectory from 0.50 through 4.20 s. For the two gap diagnostics include all 200 requested samples, even when the application would suppress output. A real renderer would reset the history on any interruption.

![[endpoint.svg]]

*Fig. D2 · Median of per-draw P95. The fixed choice is marked in amber. Axes differ vertically. Faster motion bends farther away from the fitted quadratic.*

| Comparison | Model, mm | Fit, mm | P95 wins | RMS second difference, mm |
|---|---:|---:|---:|---:|
| Training, visible | 16.41 | 14.88 | 12/16 | 4.23 → 1.70 |
| Reserved, visible | 17.81 | 14.23 | 16/16 | 4.23 → 1.70 |
| Speed ×1.35, new seed | 23.64 | 23.64 | 15/32 | 4.61 → 2.53 |
| Clean radio gap | 36.70 | 36.64 | 12/32 | 4.73 → 2.14 |
| Biased radio gap | 217.29 | 227.45 | 0/32 | 5.80 → 2.97 |

The default drawing pad applied to model forecasts scores 374.21 mm on the reserved draws. That setting serves a different activity. A completed stroke can be smoothed after capture. A moving light spot also pays for the time it takes the filter to catch up.

Second differences measure changes in both real motion and noise. The test split changes sensor errors only. The speed challenge keeps the same trajectory family. Neither establishes performance on arbitrary gestures. Test corners, abrupt stops, reversals and measured light-time variation in the [[Field protocol]] before adopting a predictor.

[Selection](../lab/src/endpoint.py) · [Frozen weights](../lab/results/output/choice.json) · [Per-draw scores](../lab/results/output/endpoint.csv) · [Summary](../lab/results/output/endpoint-summary.csv) · [Trajectories](../lab/results/output/endpoint.npz) · [Notebook 15](../lab/notebooks/15-Display.ipynb)
