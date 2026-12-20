*Architecture    /    Wi-Fi    /    Hardware and evidence*

# Which signal reaches the application?

A room link can react to a person without the person carrying a transmitter. A Wi-Fi connected sensor can also just send a result measured by another modality. The useful distinction is the source of the observation. [[Sources#Wi-Fi implementations and standards|Public specifications and pinned projects]] support this comparison.

[[Radio images]] separates measured channel coefficients, custom radios and vision labels in the foundational pose experiments. [[Joint score]] tests whether even exact joints determine the direction of a tool.

## A standard, a driver and a decision

IEEE 802.11bf-2025 was approved on 28 May and published on 26 September 2025. Its scope covers the MAC, HE/EHT physical-layer service interfaces and DMG/EDMG physical layers for license-exempt bands between 1 and 7.125 GHz and above 45 GHz. It addresses capability exchange, setup of sensing measurements, transmission and feedback. A standardized exchange supplies no room classifier, calibrated CSI callback on every laptop, application clock guarantee or metric tool pose. Older proprietary and research implementations can measure a channel independently of bf.

| Public evidence | Interface or output | What would still need checking |
| --- | --- | --- |
| Espressif ESP-IDF and esp-csi | Per-packet complex channel coefficients on supported ESP32 targets | Chip, bandwidth, training field, gain, packet clock and valid bins |
| TI SimpleLink CC35xx | SDK documents application access to CSI. TinyML example uses 52 magnitudes at 128 Hz for 2 s. | Its 800-window in-house example mixes several activities under presence in one small conference room. Independent transitions and furniture changes remain open. |
| Infineon ACW741x | Vendor announces 802.11bf CSI support | Confirm available firmware and host interface. The separate ranging claim belongs to Bluetooth Channel Sounding. |
| Intel 5300 research tool | Modified legacy driver and firmware. Installation guide targets Linux 3.2–4.2. | No assumption of support on a current Arch host |
| Nexmon CSI | Specific Broadcom chip and firmware pairs including BCM43455c0. | Device-specific support and component rights. No general Wi-Fi 6 or bf guarantee. |
| csiread | Decodes supported saved packet formats | A parser alone cannot create missing measurements. |

**Implementation check**  ESPectre documents 1 s windows on a nominal 100 Hz grid, a minimum valid fraction, hit persistence and quiet recording tests. Its feature windows and HT-LTF inputs differ from [[Device-free motion]]. RuView publishes a rate qualification and a model card. The reported 82.3% is the fraction of held-out temporal triplets ordered correctly. It does not score a skeleton or presence. A temporal positive can be closer than a temporal negative even if the representation never recovers a joint position. [[Joint score]] tests a separate benchmark that actually reports joints.

## What does a high benchmark score mean?

CSI-Bench uses several different datasets. The paper's total of 26 environments and 16 device configurations cannot be assigned to every task. Its collection used vendor-supported firmware and proprietary utilities. Its nominal rates coexist with irregular intervals (Fig. 3). Most classification examples span five seconds. Motion source recognition distinguishes a human, pet, fan or robot, with one NXP setup in Appendix A.8. Localization is a six-way room classification. Four distance bins support a separate proximity task. There is no continuous XYZ reference for the stylus.

| Multitask Transformer, action accuracy | Same distribution | Held device | Held environment | Held user |
| --- | ---: | ---: | ---: | ---: |
| Conference Tables 4–5 | 88.06% | 61.82% | 54.92% | 54.72% |
| Updated release v12 Tables 4 and 12 | 94.80% | 35.14% | 37.09% | 48.74% |

The second row is the authors' later three-seed rerun (42–44). Dataset and software both changed. Differences across rows cannot be allocated to a single model change. These are external results. [[Room transfer]] and [[Local radio calibration]] report independent measurements with other labels.

## Deployment boundary

Use a camera or instrumented range and inertial system for the object. Treat any passive motion score as a separate, consented room event with its own time window, availability and false alarms. [[Blackout indicator]] tests the value of the missing optical event explicitly. Do not overwrite a pose, infer a person from every disturbance or route an unvalidated silhouette into a stroke. A deployment test needs quiet, occupied-but-still, moving person, moving cloth alone, appliances, bystanders excluded by design and a paired obstruction reference.

## A measured position test

[[Passive position]] reconstructs the known-height triangulation result on a calibrated 32-element receiver system. It reports mean and last-packet targets on the same data and a geometry failure in the error tail.
