# Tracking through occlusion

[[Lab Notebook]] · [[Research map]] · [[Sources]] · [[Public edition|Reports and experiments]] · [[102 The release check|Release check]]

[92-page report](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)   ·   [OT-17 and OT-42 at 3.99 s](https://romantrnt.github.io/object-tracking/lab.html?lang=en&trial=visits-first&k=399)   ·   [[73 What survived the clean build|Baseline archive]]

In a simulated two-second optical outage, clean radio reduced the median peak tip error from **53.11 to 31.00 mm**. Only **1 of 32** runs stayed within 20 mm throughout the gap. [[Delayed fusion|Inspect the paired runs →]]

In the two-device replay, OT-42 returns at **3.89 s**. Its coordinates remain unavailable at **3.99 s**. Advance by 10 ms to see its next stroke start while OT-17 keeps drawing. [[Device identity|Read the message fields.]]

![[room-frame.svg]]

*The room is 10 × 10 × 3 m. The black line follows the spot on the wall. The screen illustrates line of sight. The timed gap above is imposed separately.*

**Read**   ·   [[Study design]]   ·   [[Room and rays]]   ·   [[Frames and units]]   ·   [[Release rule]]

**Two instruments**   ·   [Replay the two devices](lab/replay/index.html)   ·   [[86 Read the wire|Inspect the packets]]   ·   [[Shared radio|Measured airtime]]   ·   [[Two independent outputs|Crossings]]   ·   [[Concurrent cameras|Timing]]   ·   [[Blur at the wall|Blur]]

**Calibrate**   ·   [Choose four controls](lab/replay/index.html#fixture)   ·   [[Three touches|4,320 real placements]]   ·   [[Shaft clearance|Test the fixture]]   ·   [[Check points|From fixture to room]]

**Investigate**   ·   [[Stationary drift|111 hours at rest]]   ·   [[Stationary returns|Ten measured returns]]   ·   [[Sweep observability]]   ·   [[Display prediction]]   ·   [[An empty room|Wi-Fi under test]]

**Open**   ·   [[Instrument gallery|Application screenshots]]   ·   [[WASM bench|Simulator]]   ·   [Notebooks](lab/notebooks/00-Index.ipynb)   ·   [Run the lab](lab/README.md)

**Reproduce**   ·   [Installation](lab/README.md)   ·   [External data](lab/DATA.md)   ·   [What changed in this copy](lab/history/README.md)

---

*Simulations and external measurements.* [[Source record|Published work]] and [[01 Rebuild|independent tests]] are identified separately. The combined system has no room-scale hardware validation. [[Field protocol|Plan a physical test →]]
