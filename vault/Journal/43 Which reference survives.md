# Which reference survives?

20 December 2026 · [[Lab Notebook]]

**Question.** Can a reader audit the improvement in [[One extra block]] and the failure in [[Two gyroscopes]] without the instrumented laboratory? An extra reference is only useful while its relation to the room is known.

**Design.** Keep the room and the object as the main case. Move only the available observations, the mount error, or the initial covariance. Use the existing public [15-state filter](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/inertial.py) in a separate [moving-frame implementation](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bridge.py). Include the three joint-rotation cases of the 21-state branch. A second treatment of the same IMU report would count the same information twice. For this comparison the block has its own independent gyro.

**Build.** From the publication checkout run `python docs/bridge.py`. Motion and object disturbances use 64 children of 6319. The local pose, paired bootstrap and gyro noise use 192745, 192746 and 192747 respectively. [First build](../lab/history/development/43a-moving-frame.log) calculated the comparisons but a NumPy integer prevented JSON export. [Convert the count explicitly](../lab/history/development/43b-plain-counts.patch) and [repeat](../lab/history/development/43b-plain-counts.log).

**Check.** From the lab run `export OT_RUN=dev; . tools/env.sh; python tools/compare_release.py`. [Trial rows](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/docs/bridge-trials.csv) and [independent comparison](../lab/history/development/43c-frame-audit.log) agree within 5 × 10⁻⁹ in the reported units for all 8,704 + 1,152 common entries after decimal export. Matching shared inputs and outputs checks the port. It does not supply another experiment or measured wearable accuracy.

**Result.** A direct pose gives 10.89 mm median peak wall error, a pose via the visible block gives 16.72 mm and the room plus radio control gives 35.81 mm. With both views gone the paired change under a loose block prior is +0.63 mm, with a 95% bootstrap interval spanning zero. A mistaken tight prior increases the median peak to 64.58 mm. A change in median can even have a different sign from the median of paired changes.

**Interface.** [Interactive source](https://github.com/romantrnt/object-tracking/blob/a1b4f0b02a072add1b7d21f3f60de26fedce2664/web/evidence.js) and [test](../lab/history/tools/site.cjs.txt). An initial pass checked the drawings but missed an active-choice overflow. [All choices](../lab/history/development/43e-all-options.log) exposed 15 failures. [Inset patch](../lab/history/development/44b-desktop-inset.patch) keeps the active control inside the column. Running `node tools/site.cjs inset` on the offline HTML passed six language/width combinations (320–1400 px), including step and CSV export in the existing simulator. See [inspection](../lab/history/publication/audit/inset/inspection.json), [Russian desktop](../lab/history/publication/audit/inset/ru-1280-bridge.png) and [Chinese narrow](../lab/history/publication/audit/inset/zh-390-coast.png).

**Next.** Compare the printed formulas with the live plots. A median at each time and a median of trial peaks need different labels.
