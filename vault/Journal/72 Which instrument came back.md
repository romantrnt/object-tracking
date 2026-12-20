*72  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Which instrument came back?

The single-target [[OSC receiver]] accepts one address. The return of a pose cannot establish which physical instrument it belongs to. Extend [[Study design]] to two **equivalent** devices operating independently on the same infrastructure.

**Decision.** Keep the first instrument running through a second instrument's entry and exit. Repeat with roles reversed. Carry a registered physical ID on every message. Give each visit its own generation, its own sequence and clock state. The receiver must represent absence explicitly. A prediction must never masquerade as a newly observed pose.

**Counterexample to test.** After crossing, the nearest location or the first answer may refer to the other device. When the two views are exchangeable, the evidence supports two permutations. Reordering a result list must have no effect on either stroke. Label availability, label correctness, shared capacity and the per-device pose error need separate diagnostics.

[Design](../lab/experiments/paired/design.md) · [change](../lab/history/development/72a-pair.patch) · [checksum](../lab/history/development/72a-pair.log). This extends the historical experiments. Their scores describe one device. [[Identity loss]] studied correspondence within one body. The new question is association **between** bodies. Use [[71 One range burst]] to retain the capture time and treat delayed packets from an expired visit as stale even when the device ID is still correct.

The independent single-target reproduction continues in [[69 A clean directory]]. Next, exercise the receiving contract through permutations and missing records, then test two actual observation streams sharing room resources.
