*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Euchner, Kellner, Stephan & ten Brink. Passive Channel Charting: Locating Passive Targets using Wi-Fi Channel State Information. arXiv:2504.09924v2 (2025).

[Source document](https://arxiv.org/pdf/2504.09924)    ·    5 pages    ·    12 highlights

Open author preprint. Local reading copies only. Data published separately at 10.18419/DARUS-4973 under CC BY 4.0.

Benchmark a physical planar estimator against independent target coordinates under source, time-window and receiver ablations. Keep held-out scoring separate from training.

## Where the evidence applies

### Page 2

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    §I.B**  
Single moving target. Extra moving cloth, people or reflectors change the scattering field. They are outside this validation.

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    §II, Fig. 2**  
The second target has an engineered scattering surface. Test it separately from a person.

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    §II**  
Receiver coherence requires a reference. Four ceiling transmitters do not share that requirement.

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    §II**  
The localization problem is planar. No estimate of height, body attitude, object orientation or wall hit follows.

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    Fig. 2**  
Approximately 4.5 × 4.5 m in the figure. Use the released coordinates when measuring the extent of each actual route.

**[p. 2](https://arxiv.org/pdf/2504.09924#page=2)    ·    §II**  
33,011 packets in the human test. Check file count and source IDs. A packet is not an independent location.

### Page 3

**[p. 3](https://arxiv.org/pdf/2504.09924#page=3)    ·    §III**  
The published clutter basis may contain moving targets. Fit separate bases on reserved data and compare against a quiet interval.

**[p. 3](https://arxiv.org/pdf/2504.09924#page=3)    ·    §III**  
One-second intervals. A mean reference is different from the location when the estimate becomes available.

**[p. 3](https://arxiv.org/pdf/2504.09924#page=3)    ·    §IV, Eq. 1**  
Covariance over columns. The front end reports one dominant direction per receiver. Compare an independently implemented spatial scan.

### Page 4

**[p. 4](https://arxiv.org/pdf/2504.09924#page=4)    ·    §VI**  
Fitting the map to reference locations makes the final score frame-dependent. Require a fixed physical frame for wall use.

### Page 5

**[p. 5](https://arxiv.org/pdf/2504.09924#page=5)    ·    Table I**  
Human test, triangulation R95. The adjacent robot-trained network has 1.423 m. Neither quantity is a three-dimensional maximum.

**[p. 5](https://arxiv.org/pdf/2504.09924#page=5)    ·    Table I**  
Robot test, supervised R95. The ranking reverses on a human. Report models and target separately.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py Passive-2025 path/to/original.pdf
```

Local output  ·  `library/annotated/Passive-2025.pdf`  
SHA-256 of the original  ·  `21732234dbc1a35e757f349458c466764410f60029191d1c2f9cd76ec2fa6bf7`  
[Locations and source hashes](../provenance/reading-index.json)
