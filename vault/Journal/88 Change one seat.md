*88  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Change one seat

**20 December 2026**   ·   [[87 An axis the distance cannot see]]   ·   [[Three touches]]   ·   [[Shaft clearance]]

### 01    Reuse the observations

The [plan](../lab/experiments/metrology/plan.md) holds the control count, test seats and acquisition files fixed. TF-001 reduces overall three-control test RMS by 0.476 and 0.789 mm. It loses on 18 and 16 files. Compare signed coordinates and fitted points using an independent quaternion solution. [Diff](../lab/history/development/88a-register.patch) · [log](../lab/history/development/88a-register.log) · [results](../lab/results/TF-001/summary.csv).

Recover the nominal centres from the original mesh. TC-001 detects 39 separate seats. With a directed frame, substituting nominal coordinates as the scoring reference makes the stereo result look better by 0.258 mm. [Diff](../lab/history/development/88b-seats.patch) · [log](../lab/history/development/88b-seats.log) · [data](../lab/results/TC-001/impact.csv).

After seeing the extremes, enumerate all 4,845 quadruples over the 20 eligible seats. The geometric prediction tracks the broad ranking, Spearman 0.769 and 0.896. The residual on those same four controls reverses association in the stereo rig, −0.389. Fitting to previously measured *target* errors can improve the choice for a new operator on this fixture. Its training cost and the repeated test locations limit that conclusion. [TG-001 code](../lab/history/development/88c-all-plans.patch) · [log](../lab/history/development/88c-all-plans.log) · [operator folds](../lab/results/TG-001/folds.csv).

### 02    Does the winning set admit the tool?

The original handheld geometry and access directions are unknown. Test a transparent hypothetical pair of capsules. The TM-001 Open3D model finds 46 unresolved directions near contact out of 20,772 and six vertical collisions, including seat 27 in the preferred set. A sparse azimuth grid alone cannot establish access in a complete cone. [Code](../lab/history/development/88d-access.patch) · [log](../lab/history/development/88d-access.log) · [mesh and assumptions](../lab/results/TM-001/setup.json).

The first triangle search hit a memory guard at the second seat. Adding radial and angular support bounds carried the 0.04° search to the fourth seat before another stop at 471,316 candidates. Retain the actual lower and upper brackets and target 0.25°, already a fortieth of the tilt step. Never classify a requested direction from the midpoint of an unresolved bracket. TK-003 completed all 36 seats with maximum union width 0.2412°. [First search](../lab/history/development/88e-cone.patch) · [stop](../lab/history/development/88e-cone.log) · [bounded search](../lab/history/development/88f-support.patch) · [stop](../lab/history/development/88f-support.log) · [revision](../lab/history/development/88g-bracket.patch) · [complete bounds](../lab/history/development/88g-bracket.log).

Replacing 27 by 21 admits 10° for the nominal holder. Testing 0.25 mm of extra radius changes two control IDs relative to the unconstrained optimum. [TR-001 edit](../lab/history/development/88h-tolerance.patch) · [output](../lab/history/development/88h-tolerance.log) · [tradeoff](../lab/results/TR-001/robust.csv). A real build needs a fresh tolerance stack.

### 03    Reproduce

From the lab root, with the project Python path set and new run names. Use the separate Open3D environment for the mesh query.

```sh
cd development/metrology
python fetch.py --verify
python register.py TF-local
python seats.py TC-local
python allsets.py TG-local
"$LAB/.geometry/bin/python" access.py TC-local TM-local
python cones.py TK-local TC-local TM-local
python margin.py TR-local TC-local TM-local TK-local
```

The [first figures](../lab/history/development/88i-plates.patch) clipped the upper rank band at 7.9 mm. Check both extrema, allow 9.25 mm and improve spacing below the paired plots. [Revision](../lab/history/development/88j-axes.patch) · [final charts](../lab/results/PL-009/figures). Next make arbitrary four-seat choices inspectable without using the test errors to select them.
