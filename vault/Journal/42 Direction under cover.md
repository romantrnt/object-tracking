*42  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does the block correct the direction or the position?

**Test.** Extend [[41 A moving origin]] on the unchanged [[Delayed fusion]] path. Start with the existing 32 sensor draws and append 32 deterministic children of seed 6319. Use 192745 for block and correction noise, 192746 for the 20,000 paired resamples. All frames are synthetic. The block-to-object separation was 0.460–0.606 m during the 50 optional capture instants.

[First implementation](../lab/history/development/42a-block.patch) · [execution](../lab/history/development/42a-block.log) · [24 configurations](../lab/results/block/design.json) · [raw streams](../lab/results/block/sensors.npz) · [known trajectory](../lab/results/block/truth.npz). The analytical composition derivative agreed with central differences to $4.63\times10^{-10}$. The original clean and biased gated trials retained the same tip, attitude and wall peaks. In [[One extra block]] the position term accounts for much of the wall improvement. An unseen 0.5° mount error on attitude alone made the wall worse in 53 of 64 pairs.

## Can the block share the same blindness?

Dropping its world pose caused a registered-pose filter to revert exactly to the baseline. That result only answers what happens to a discarded link. To use the relative rotation itself, I [added six states](../lab/history/development/42b-joint-gyro.patch), a second gyro and cross covariance. Seeds 192747 and 192748 generate the second IMU and paired resamples. [Trace and positivity checks](../lab/results/block/coast.npz) · [derivative and control checks](../lab/results/block/coast-design.json) · [execution](../lab/history/development/42b-joint-gyro.log).

[[Two gyroscopes]] reproduces the original and registered-orientation controls to less than $3\times10^{-12}$ mm for both tip and wall. In the unknown-bias experiment a **loose prior** gave a paired median change of +0.63 mm on the wall with an interval crossing zero. Overconfidence increased median peak miss to 64.58 mm. A local rotation cannot in general serve as fresh room attitude.

## Operator checks

[Three drawings](../lab/src/block_plot.py) · [notebook source](../lab/tools/book_block.py) · [RRD export](../lab/src/block_view.py) · [viewer and notebook run](../lab/history/development/42d-block-tools.log). The first [full trajectory screenshot](../lab/DATA.md) let initialization dominate the vertical scale. Restrict the view to 1.39–3.80 s around the actual cover and keep the original [420 samples](../lab/results/block/first.npz). The [[Instrument gallery]] shows the result. The [Jupyter check](../lab/notebooks/25-Block.ipynb) draws 100,000 perturbations at a fixed capture to check cross covariance, and translates the two frames together to construct two 150 mm-separated wall hits from identical local observations.

```bash
export OT_RUN=dev
. tools/env.sh
for module in block carried block_plot block_view
do python "src/$module.py" || exit 1
done
python tools/workbooks.py 00 25
bash tools/view-rerun.sh block
node tools/jupyter.cjs 25-Block
```

**Next.** Keep the comparison secondary to the direct room result in print, show the weak and overconfident references, and check the proposed published calculations independently.
