*06  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Is the velocity estimate responsible?

**Experiment.** At the third delivery after a 2.5 s blackout, substitute exact position, velocity, both or neither in the **synthetic** error state. Repeat that constraint when a delayed update revisits the same time. Keep all observations fixed. The use of exact truth makes this an oracle diagnostic, unsuitable for deployment.

| Intervention | Any tip breach in 100 ms | Largest peak |
|---|---:|---:|
| None | 54/64 | 27.80 mm |
| Position only | 58/64 | 27.82 mm |
| Velocity only | 0/64 | 16.74 mm |
| Both | 0/64 | 5.04 mm |

In the [[04 False restart|4.322 s case]], velocity error at release was 1.583 m/s. Correcting position alone left that velocity untouched. Correcting velocity cut the peak to 13.18 mm. This supports the velocity explanation on the chosen motion. It does not make truth available to a tracker.

**Separate control.** [[05 Four rays]] used a one-sided training region. A checkerboard split covering both halves selects N5, N6, N8 and N9. On the other 96 positions its P95 improves from the upper four's 12.07 to 11.39 mm, while its worst point grows from 21.66 to 27.25 mm. Optimizing P95 is a questionable objective for a maximum-error requirement.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python src/challenges.py
```

[Code change](../lab/history/development/06-controls.patch) · [Log](../lab/history/development/06-controls.log) · [Per-onset interventions](../lab/results/timing/oracle_intervention.csv) · [Balanced test](../lab/results/geometry/balanced.json)

These controls separate reference-frame error in [[IR cameras]] from state error at the moment of [[Release rule|release]].

**Next, specified before testing.** Replace the unavailable truth velocity with a straight-line fit to arrived IR and Lighthouse positions versus capture times. Weight by inverse squared nominal amplitude. Compare to the unmodified filter at identical release epochs 3, 6 and 10 on the same 64 starts for 2.5 and 3 s loss. Report both the waiting time and failures.
