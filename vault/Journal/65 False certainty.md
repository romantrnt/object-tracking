*65  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

## Can a tighter condition make a bad answer look better?

In the first [[Phase continuity]] sweep even the slowest bound admitted no wrong unique answers on stored example 2. Try a deliberately too-low limit. With v = 0.10 m/s, 4 mm allowance and 12 lost packets, the median bound is 37.50 mm. Half the wavelength is 37.54 mm. Almost any shortest wrapped step will pass. Indeed **1,783 of 1,783** windows admit exactly one answer, of which **266** conflict with the full sequence. No physical speed is inferred. Counting overlapping windows does not supply 1,783 independent trials.

[Archive scores](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/winding.csv) · [extended grid](../lab/history/development/65e-wrong.log) · [enumeration code](../lab/history/development/65g-enumerate.patch) · [integer comparison](../lab/history/development/65g-enumerate.log). Run `python docs/order.py` in the publication tree, then `python tools/compare_measurements.py` in the independent workspace. The second path enumerates candidate periods, while the first uses interval endpoints. All 420 counts agree.

## Make the control visible

Added the [seven translated controls](../lab/history/development/65a-controls.patch). The first syntax test used a nonseekable file descriptor that Node could not reopen. Piping standard input into `node --check` succeeded. Chromium opened the built page, changed 20 sections and downloaded the original 6,001-row CSV. [First browser test](../lab/history/development/65b-ui.log) · [new assertions](../lab/history/tools/site.cjs.txt).

The [first vector build](../lab/history/development/65c-stills.log) caught two Russian labels touching zero on p. 74. A combined edit exceeded the shell argument limit before any writes. Applied code and layout separately. Shortened the label, added a white field behind the 6 m annotation and distinguished unique wrong answers from unique matches. [Final print build](../lab/history/development/65f-layout.log) · [render comparison](../lab/history/publication/audit/print-wind/report.json) · [page 74](../lab/history/publication/audit/print-wind/RU-74.png) · [two profiles](../lab/history/publication/audit/print-wind/RU-72.png).

All three reports now have 76 pages locally. Each original page except the contents renders identically at 1×. [Six browser layouts](../lab/history/publication/audit/wind/inspection.json) · [mobile](../lab/history/publication/audit/wind/zh-390-quiet.png) · [reopening](../lab/history/publication/audit/wind/ru-1280-slow.png). Run `node tools/site.cjs wind` and `python tools/print_review.py wind` in the configured environments. These checks use local exports. **Next** · publish the method and licence trail in each language, verify the entire build and audit exported material.
