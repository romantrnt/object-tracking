# Two physical instruments, one room

20 December 2026. Extension to the single-target study. Synthetic preregistered comparisons for this workspace.

## Required behavior

Two equivalent handheld instruments share the calibrated room. Either must work alone. Joining, leaving, losing packets or returning never hands an identity to the other instrument. Both may start or disappear together. The physical device ID is stable across visits. Each visit receives a distinct generation. Output sequence, capture history, status, trigger, stroke, clock fit and initialization are local to that physical ID. The consumer sees an explicit state for each configured identity on every requested tick. No pose is presented for unavailable data. Do not bridge paint through loss.

## Tests before interpretation

- Check both solo orders, simultaneous entry, asynchronous exits, full absence, restarts and loss around a crossing. Inject old-session packets that arrive after re-entry, duplicate, missing, inconsistent and wrong-source observations. Reverse input order and output delivery order. Check each destination separately from end to end, including an idle peer.
- Compare identical motion and noise at identical epochs. Separate the case of sufficient room capacity, a fixed reservation for each device, a shared work-conserving schedule and oversubscription. Report delivered opportunities and timeliness, with solo baselines on the same input. Preserve distinct clock offsets and skew. An unrelated exit must never invalidate the other state. A slot policy can still change quality and needs a separate comparison.
- Keep decoded identities independent of truth. Use hardware-origin labels where they exist, qualify active codes and their time slots, and refuse unassigned optical observations. Compare an unsafe positional or order-based assignment. Test an apparently valid identity substitution as a limit on what a stable field can prove. A decoded symbol is not a physical binding by itself.
- Report centre, tip, angle and wall coordinates per device. Include total requested, present, current, predicted, unavailable, wrong-ID and incorrect issued counts. The demanding 20 mm limit applies to maxima. Report recovery from each gap and joint working time without pooling away one device. Keep all scoring truth downstream of the estimator.
- A horizontal image crossing can happen with physical depth or height separation. Check minimum physical separation against a stated slender body model. For indistinguishable observations construct the label-permuted alternative. Do not claim that a decoder, shared exposure, synchronization, sweep path or radio airtime has been measured on hardware.

The first gate is a consumer test. A working consumer is necessary and insufficient for multi-target tracking. Subsequent trials must use common observation and scheduling logic.
