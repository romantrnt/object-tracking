*Object Tracking    /    Reading record    ·    [Sources](../../Evidence/Sources.md)*

# Zhu, Hu, Gao, Wang, Wang and Liu. CSI-Bench. NeurIPS 2025 Datasets and Benchmarks.

[Source document](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf)    ·    26 pages    ·    11 highlights

Public conference PDF, local study and highlights only. The separately hosted data release v12 is listed CC BY-NC-ND 4.0. No participant files downloaded.

Define allowable comparisons for motion sources, precision, room labels, device shift and hardware availability. Keep the conference and updated source results distinct.

## Where the evidence applies

### Page 2

**[p. 2](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=2)    ·    Section 1, Fig. 1**  
Overall corpus counts span multiple tasks. They are not the denominator for a specific hardware transfer.

### Page 4

**[p. 4](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=4)    ·    Section 3.3**  
Commercial deployments used vendor-assisted firmware and drivers. An off-the-shelf router need not expose comparable host data.

### Page 6

**[p. 6](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=6)    ·    Fig. 3, Section 4.1**  
Retain missing windows and report clock checks when building a coverage estimate.

**[p. 6](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=6)    ·    Section 4.2**  
This preprocessing waits on a multi-second input. It does not establish a point-by-point display rate.

### Page 7

**[p. 7](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=7)    ·    Section 5.1**  
No empty-room negative class for this task. A motion-source score is not a false-positive rate.

**[p. 7](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=7)    ·    Section 5.1**  
The room-level task is categorical. Even a perfect class prediction supplies no metric XYZ.

### Page 9

**[p. 9](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=9)    ·    Section 6, Table 5**  
Published out-of-domain metrics are specific to the 2025 edition. Check the separate corrected data and code release before transferring results.

### Page 19

**[p. 19](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=19)    ·    Appendix A.7**  
Room labels are not motion-capture positions.

### Page 20

**[p. 20](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=20)    ·    Appendix A.8**  
The motion-source task uses one reported NXP setup. It does not sample every chip in Table 7.

### Page 21

**[p. 21](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=21)    ·    Appendix A.9**  
Four distance bins for proximity. The protocol does not provide centimetre-scale continuous regression.

**[p. 21](https://proceedings.neurips.cc/paper_files/paper/2025/file/f7c68372b3d39e8d7a093eb2edaaad87-Paper-Datasets_and_Benchmarks_Track.pdf#page=21)    ·    Appendix A.9**  
Original multi-task exclusion. Keep the later v12 scores under separate provenance.

## Make a local working copy

Obtain a copy from the author, publisher or archive if permitted. In the lab folder use the matching original as input. This command uses PyMuPDF. It verifies the source before placing page highlights and checks the saved file.

```bash
python tools/highlight.py CSI-Bench-2025 path/to/original.pdf
```

Local output  ·  `library/annotated/CSI-Bench-2025.pdf`  
SHA-256 of the original  ·  `0fb4e2d9629657b14964bbf09a7b1378d8869aa20d73cf932dbedb29490b5fe2`  
[Locations and source hashes](../provenance/reading-index.json)
