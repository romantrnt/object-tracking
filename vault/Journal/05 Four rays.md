*05  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can four good views beat four convenient ones?

**Question.** The fixed-gain model has a visibility switch. An additional clear ray above that threshold cannot refine its estimate. Test geometry separately with an identified point.

**Choice.** I used separating axes for the segment–box intersection, singular values for local sensitivity, an adjugate identity to rank four-camera groups and a stacked cross-product least-squares fit by SVD. The source uses slab intersections and normal equations. The same points, camera positions, noise stream 11623 and 50 mm prior standard deviation are fixed by [the comparison](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/comparison.md).

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/geometry.py
```

**Replica.** The solver agreed on every encoded cell in 45 maps, 30 summary rows and five noisy-ray strategies. With 192 targets × 32 draws, pooled P95 was 12.06 mm using the upper four, 7.97 mm choosing four by prior and 6.47 mm using all nine. A 30 mm common translation preserved every fitted line residual yet spoiled all 6,144 point estimates relative to the room.

**Extension.** I also picked a single subset from all 126 combinations using the lowest spatial P95 bound on the west half. N1, N4, N8 and N9 delivered 8.88 mm P95 there but **18.20 mm** on the east half. The ceiling position minimizing the worse of the two mirrored screen scores is (5,5,2.9) m among the 25 candidates. A tuned subset failed to generalize. A balanced training split is needed to distinguish overfitting from poor spatial coverage.

**Counterexample.** Fix the antenna at (5,3.92,1.5) m and turn the body 10° around it. All nine ranges agree to roundoff. Tip separation equals $2(260)\sin 5^\circ=45.32$ mm. A single range burst cannot identify the 6D pose. This result does not rule out additional information from dynamics.

[Source change](../lab/history/development/05-geometry.patch) · [Run log](../lab/history/development/05-geometry.log) · [Input rays](../lab/results/geometry/rays.npz) · [Fit table](../lab/results/geometry/rays.csv) · [Bounds](../lab/results/geometry/bounds.csv) · [Visibility](../lab/results/geometry/visibility.csv) · [Rank checks](../lab/results/geometry/observability.json)

The spatial split, the mirror counterexample and the hidden rotation of a [[UWB]] tag are derived in [[Room and rays]].

**Next.** Check the balanced split and intervene on velocity at the false recovery in [[04 False restart]].
