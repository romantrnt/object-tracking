*57  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a standards badge supply measurements?

**Question**  The existing [[UWB]] channel returns tag-specific observations. What can a Wi-Fi implementation deliver on its own, and which reported results are relevant to a brush?

**Check**  Read the published amendment summary, working-group scope and device manuals. Compared the licensed records, project terms and evaluation contracts in [[Sources#Wi-Fi implementations and standards|Sources]]. The [dated repository register](../lab/provenance/catalog/radio-implementations.json) captures public metadata and revisions. It uses `gh api repos/OWNER/REPO` and `gh api repos/OWNER/REPO/commits/BRANCH`. No live sensing, installation of drivers or participant identification.

**Primary paper**  [CSI-Bench](../lab/reading/CSI-Bench-2025.md#page-7) · [annotation selection](../lab/history/development/57a-bench-notes.patch) · [validation](../lab/history/development/57a-bench-notes.log). Inspected definitions, signal checks and appendix against the authors' [updated tables](https://github.com/guozhen-jenn-zhu/CSI-Bench-Real-WiFi-Sensing-Benchmark/blob/b1beac7b0fa46e01748901195ecfbe309dfc0180/RESULTS.md). The archive listing is 81,519,442,469 bytes. The public comparison needs the protocols and reported scores only. No sensitive tasks or personal data were processed.

**Observation**  [[Wireless sensing]] keeps the conference and corrected-release rows separate. A 94.80% action score becomes 37.09% on the held environment in the updated Transformer tables. A six-class room label and a temporal ranking cannot locate a brush.

**Next**  Evaluate presence in a dataset with three occupancy states and passive localization in a dataset with both tracking ground truth and synchronized arrays. The two test different hardware and questions.
