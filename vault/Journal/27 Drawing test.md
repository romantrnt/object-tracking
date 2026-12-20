*27  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# What gets drawn when tracking fails?

**Contract.** Page 22 of the [English report](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/dist/Object-Tracking-EN.pdf#page=22) describes the proposed receiver message. Replaying local bytes makes the application boundary testable before connecting a device. Use the original example, then the first delayed range draw, seed `6319`. The timeout and quality thresholds in [[OSC receiver]] are local engineering choices. No network I/O.

~~~sh
python -m pytest -q -p no:cacheprovider tests/test_output.py
python src/output.py
node tools/pad.cjs
python src/stroke.py
python src/endpoint.py
python tools/workbooks.py 00 15
~~~

**Pass 1.** Two tests pass, including the known byte offsets and a watchdog tick without a new message. The replay turns 420 packets into 189 points, five segments and 184 cubic spans. Duplicate and delayed copies add no points. Float32 round-trip errors at the centre and spot stay below 0.34 µm.

[Codec change](../lab/history/development/27-osc.patch) · [Results](../lab/history/development/27-osc.log) · [Messages](../lab/results/output/poses.oscstream) · [State changes](../lab/results/output/transitions.csv)

**Pass 2.** Listen to drawing commands in a private page loaded from the desktop build. At five slider settings, the numerical copy reproduces all 4,410 Bézier coordinates within $4.55\times10^{-13}$ px. Apply the same adaptive cutoff to a separate, fully visible wall trajectory, normalized by 10 m and 3 m. At 30 ms horizon, the default setting raises P95 from 18.74 to 377.58 mm on draw zero. The lower second difference comes at a high price.

[Browser check and filter](../lab/history/development/27b-display.patch) · [Output](../lab/history/development/27b-display.log) · [Browser controls](../lab/results/output/pad.json) · [Endpoint table](../lab/results/output/display.csv)

**Pass 3.** Preselect a causal polynomial on draws 0–15. Keep its coefficients fixed for 16 reserved draws, then speed up the motion and redraw all sensors with seed `27860`. The 17-sample fit improves every reserved P95, only 15/32 on the faster path and **0/32** during persistent bias. All 32 biased traces look smoother.

![[endpoint.svg]]

*Fig. 27 · The vertical rule is the training choice. The baseline predicts from velocity and gyro. A causal fit to past wall hits is sensitive to trajectory speed. Both axes use linear units.*

[Selection code](../lab/history/development/27c-causal-endpoint.patch) · [First output](../lab/history/development/27c-causal-endpoint.log) · [Revised axes and notebook](../lab/history/development/27d-endpoint-book.patch) · [Rerun](../lab/history/development/27d-endpoint-book.log) · [Independent fit](../lab/notebooks/15-Display.ipynb)

**Decision.** [[Display prediction]] is a rendering experiment. It cannot certify a pose or override the [[Release rule]]. Next run every dependency from an empty output directory and compare the stored results.
