*31  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Does a stream of poses count as repeated evidence?

**Starting point.** [[Stationary returns]] showed serial dependence. The published proxy transmits an OpenVR matrix with no optical timestamp. I inspected the [OpenVR application header](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h), [driver definition](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr_driver.h) and [OpenXR space rules](https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/spaces.adoc). The initial source retrieval failed when a shell variable shadowed the executable search path. Renaming it recovered the pinned definitions. [[Runtime pose]] records the component decisions.

**Choice.** A static common truth lets the covariance of the mean be calculated directly. It avoids inferring proprietary filtering from a motion trace. Seed 206173. Use 8,192 independent draws and the same random vectors in each proposed mechanism.

```sh
export OT_RUN=dev
. tools/env.sh
python -m pytest -q -p no:cacheprovider tests/test_opaque.py
python src/opaque.py
python src/dependence_plot.py
python tools/workbooks.py 00 19
```

**Observation.** Mean NEES at 60 reports goes from 3.004 for independent samples to 130.105 under the wrong model for shared and serial errors. Equal-weight CI changes the bound with no change to the mean. A 30 mm translation defeats that protection. See [[Dependent estimates]], [code diff](../lab/history/development/31-opaque.patch), [log](../lab/history/development/31-opaque.log), [decision table](../lab/results/opaque/policy.csv), [plate](../lab/results/figures/dependent-poses.svg) and [notebook log](../lab/history/development/31b-dependence-plate.log).

**Reading check.** [Original working-copy tool](../lab/history/development/31c-working-copies.patch) matched a CI phrase within SCI on the same page. Inspecting the raster caught the ambiguity. The [fix](../lab/history/development/31d-unique-passages.patch) requires one text hit, reopens every copy, counts highlights and rechecks the original digest. [Validation](../lab/history/development/31d-unique-passages.log) · [paper](../lab/reading/CI-2024.md).

**Next.** Remove runtime uncertainty altogether and construct two physically consistent motions with identical raw inertial and radio histories.
