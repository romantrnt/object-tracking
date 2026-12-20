*41  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can one local reference improve the direction of a stroke?

**Question.** A tracked room can lose sight of the object. A single block might retain a short-range orientation link. It might also move, slip, lose its own room reference or provide stale data. Which quantity remains useful in each case?

## What the papers actually measured

I read [Aura](../lab/reading/Aura-2019.md) across pp. 300–312. Three sequential field excitations, an off interval and a 10 Hz low-pass stage separate the coil measurements from the final pose. The evaluation used a Vicon reference, one wearer, 15 minutes of training motion and two additional test minutes. The 3D median is head-relative. The region of the position model was selected using reference position. Treating its median as independent Gaussian room noise would import several unjustified assumptions.

The paper's reference 30 led to the [body-mounted experiment](../lab/reading/Roetenberg-2007.md) of 2007. Its 120 Hz inertial path receives magnetic corrections at 1.67 Hz. A 60 ms magnetic burst spans real motion. The paper also identifies correlation when another attitude estimate reuses inertial signals. [[Moving reference]] derives the consequence for the coordinate system. Both articles are restricted to the local reading library.

The first [annotation attempt](../lab/history/development/41a-aura.log) failed. The author PDF assigned each word space a taller font box. Group [adjacent runs on the same baseline](../lab/history/development/41b-split-spaces.patch) and verify a single-line height before annotation. I rendered [Aura p. 308](../lab/reading/Aura-2019.md) and [the RMS table](../lab/reading/Roetenberg-2007.md) after reopening the working copies. The [reading index](../lab/provenance/reading-index.json) records original fingerprints and 21 new annotations.

```bash
export OT_RUN=dev
. tools/env.sh
"$LAB/.repro/bin/python" tools/annotate.py Aura-2019 Roetenberg-2007
```

**Decision.** Keep the existing [[Delayed fusion]] signals, estimates, offsets, 100 Hz step and 2 s optical gap for a paired test. Compare relative information alone, orientation in room axes, a complete registered pose and a surviving direct sightline. Vary registration quality, offset and time alignment. The principal effect is the change in direction and projected error. Also measure the end gyro bias, uncompensated angular rate noise, centre and tip. All values in that test will be synthetic.
