*25  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can the source grip diagram predict a usable pose?

**First, establish the interface.** [[02 WASM export]] exercised one browser bookmark. Use the compiled module directly here to test engine calls on inputs away from the default. Seed `251120`. Recompute angles with rotation matrices and the pulse motion by piecewise integration. For a grip, evaluate the exact inclusive boundaries in the source page and check the mapping against the physical drawing in [[11 Fixtures]].

~~~sh
python src/wasm_audit.py
python src/grip.py
python src/grip_direct.py
python tools/workbooks.py 00 13
~~~

All 4,096 sight masks, 130 grip masks and three height histograms agree. Of 2,084 poses, 167 have an in-bounds forward intersection. The ten tilted-IMU channels agree to $6.7\times10^{-15}$ in native units. See [[WASM bench]] and the [numerical fixtures](../lab/results/abi/cases.npz).

[Engine adapter and checks](../lab/history/development/25-wasm-audit.patch) · [Output](../lab/history/development/25-wasm-audit.log) · [Grip code](../lab/history/development/25b-grip.patch) · [First fit](../lab/history/development/25b-grip.log)

**New test.** Counting markers ignores which cameras see each one. For every integer grip centre from 18% to 82%, apply the exact web mask to the 601 exposed frames of [[Pixel reconstruction]], seed `440719`. Use the same camera noise each time. Count missing frames in the denominator.

![[grip.svg]]

*Fig. 25 · A 36% band. Solid lines on the right require a pose. Dashed lines additionally require the wall coordinate within 20 mm. The estimator triangulates before alignment.*

**Unexpected reversal.** At a 50% centre, eight installed emitters yield 209 wall passes against 336 for four. The extra observations change the rigid fit. Test the solver separately before making a hardware recommendation. With six direct reprojection iterations, the counts become 541 and 484. There are still only 140 passes with eight emitters at 69%. [[Grip coverage]] explains why this geometry is difficult.

[Direct-fit change](../lab/history/development/25c-grip-pixels.patch) · [Second fit](../lab/history/development/25c-grip-pixels.log) · [All settings](../lab/results/abi/grip-direct.csv) · [Frame errors by mask](../lab/results/abi/grip-pixels.npz)

**Presentation check.** [Notebook 13](../lab/notebooks/13-Grip.ipynb) executed, but an inspection found literal backslash-n pairs in two headings. [First generator](../lab/history/development/25d-abi-book.patch) · [Execution](../lab/history/development/25d-abi-book.log) · [Typesetting change](../lab/history/development/25e-book-typeset.patch) · [Corrected execution](../lab/history/development/25e-book-typeset.log).

**Next.** Isolate the opposite optical path. A stationary sweep, a rotating receiver and an emitted LED do not share the same visibility conditions.
