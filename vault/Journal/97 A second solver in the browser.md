# Solve the bench again on a phone-sized screen

20 December 2026 · [[Lab Notebook]]

The [four-point registration tool](../lab/replay/index.html#fixture) now takes a second path through [[94 Four controls on the bench]]. The selected four coordinates alone centre the two clouds in each file. I form the symmetric four-dimensional quaternion residual matrix and use Jacobi rotations to obtain its smallest eigenvector. This proper rotation tests the SVD implementation independently. [Source snapshot](../lab/history/development/97b-exercise.patch) · [Artifact digests](../lab/history/development/97b-exercise.log).

[Node comparison](../lab/history/development/97a-quaternion.log) across all 9,690 set and instrument combinations gave a maximum control or test RMS change of $1.15\times10^{-8}$ mm or less. The 20 mm exceedance counts matched. All 40 access cases agreed with the triangle-based reference. That agreement verifies implementation and data transport. It cannot validate the hypothetical holder.

### A test that was wrong

The first browser check expected the selector to have no feasible layout at 45° and a 0.25 mm radial margin. It failed. The [original brackets](../lab/results/TR-001/bounds.csv) and the [rank table](../lab/results/TR-001/robust.csv) give **one** surviving set, 3, 5, 9, 19. I checked the lower and upper counts at 50° too. Both give zero at all four margins. The corrected interface and tests include both cases.

```bash
python replay.py
node docs/check_geometry.cjs "$RESULTS"
node docs/check_replay.cjs dist/lab.html
```

`RESULTS` is the folder holding TG-001 and TR-001. The browser test uses Playwright Core and the Chromium executable. Six local browser sessions covered EN, RU and simplified Chinese at 390 and 1,380 CSS pixels. Confirmed presets, mouse, keyboard, the disabled state, both direct downloads and an address reload. The original player passed all 14 trials in the desktop sweep. I inspected the six fixture views in light and dark settings, including the labels, table and P95 marks.

![[bench-browser.png]]

*Chromium, Russian, 1,380 px. The release view shows points 9, 10, 21 and 32, a 10° tilt and no extra radius. [Open the two-device stream](../lab/replay/index.html#record) · [[86 Read the wire]] · [[Three touches]] · [[Shaft clearance]]. The screen uses F. Salerno's [v2 measurements](https://doi.org/10.17632/jxww2xj2dr.2), transformed as described in [[94 Four controls on the bench]], under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*
