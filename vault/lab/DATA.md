# External datasets and access conditions

[Laboratory](README.md) · [Sources](../Evidence/Sources.md) · [Notebook index](notebooks/00-Index.ipynb)

The public archive contains experiment code, derived tables, notebooks with outputs, and first-party simulations. It does not mirror paper collections or external archives. A reader can inspect the published results and repeat the synthetic studies offline. For a measurement, fetch only the groups that the calculation reads. Run the commands here from `vault/lab` after setting up the [full Python environment](README.md#full-lab).

```bash
python tools/data.py list
python tools/data.py fetch stylus vive
python tools/data.py verify stylus vive
```

The [download manifest](provenance/downloads.json) names the frozen input, byte length, public URL and SHA-256 for 85 files. The separate UTIL reader checks 236 selected members. The original lab counted auxiliary files as inputs too. A file already in place must match. An interrupted download does not replace a good file. If a host changes a link, get the **same version** from the named archive, place it at the indicated relative path and run `python tools/data.py prepare GROUP` followed by `python tools/data.py verify GROUP`. Use the access terms of each source. Do not copy unrelated records into this folder.

| Group | Approximate transfer | What is reconstructed |
|---|---:|---|
| `stylus` | 2.1 MB | 18 · CNC holds, interruption and recovery |
| `ranges` | 2.1 MB | 20 · static anchor reports and missing positions |
| `vive` | 5.7 MB | 21 · tracking returns and reference changes |
| `util` | Selected portions of 1.86 GB | 23 · signed TDoA, geometry and flight timeline |
| `channel` | 9.2 MB | 27, 28, 37 · sequence, channel and phase controls |
| `indoor` | 135 MB | 29 · radio features and source thresholds |
| `esp` | 645 MB | 30 · transfer across rooms and people |
| `presence` | 12 MB | 32 · label schedule and occupancy control |
| `passive` | 4.74 GB | 33, 34 · synchronized arrays, quiet intervals and false alarms |

The table gives provenance for each chapter. Several notebooks start from a derived table already in the repository and need the download only when rebuilding that table. For a complete new run fetch all groups, generate the record reader and verify the files before invoking `python run.py full my-run`. Allow room for temporary archives and a second set of outputs. The UTIL reader checks for more than 5 GiB free **after** the other downloads.

## Tracking returns

- [K. Rijnieks, Lighthouse Stylus characterization v2.1.0](https://doi.org/10.5281/zenodo.23338806) and [archived tree](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084). CC BY 4.0. Read the held CNC positions and SteamVR records in [the return study](../Evidence/Stationary%20returns.md). The [hardware archive](https://doi.org/10.5281/zenodo.21538083) is independent of these inputs. Hardware, software and documents have separate terms. No manufacture or room-scale result follows from these measurements.
- [Niehorster, Li and Lappe, Vive data v1.0.0](https://doi.org/10.5281/zenodo.569884), CC BY 4.0. The analysis reads the numerical records in the original ZIP and independently checks matched returns. The earlier Vive generation does not give a current receiver accuracy specification.
- [A. Moragrega, indoor UWB v2.0](https://doi.org/10.5281/zenodo.5996710), CC BY 4.0. Survey sheet, source notes and 62 static archives. Retain invalid reports. Check both 7-Zip and UnRAR decoders.

## UTIL

[Zhao, Goudar, Qiao and Schoellig, UTIL](https://learnsyslab.github.io/util-uwb-dataset/) publish the [v1.0 release](https://github.com/learnsyslab/util-uwb-dataset/releases/tag/dataset-v1.0) for research. The workspace keeps independent analyses and summary statistics. It omits their original samples, dense trajectory series, event extracts and flight recording. The [selection manifest](provenance/catalog/util-data.json) freezes the inputs for 39 constellation-four flights and static controls. See the [block reader](tools/public_util.py) for member checks and the signed clock convention in [Sources](../Evidence/Sources.md).

```bash
python tools/data.py fetch util
python run.py util util-data
python run.py check-run util-data
OT_RUN=util-data bash open.sh flight
```

The `util` run creates a new `runs/util-data/tdoa` directory plus the recording. For the original workspace transfer, GitHub served HTTP byte ranges. A proxy that removes Range support or a changed archive must be resolved before using this reader. Retain attribution and check the authors’ terms.

## Shared receivers

[Shalaby et al., MILUV](https://doi.org/10.25452/figshare.plus.28386041.v1), CC BY 4.0. Three constellation-zero recordings supply measured transaction timestamps. The paired study transfers a schedule and simulates its own ranges. The [frozen schedule](results/MT-002/schedule.csv) suffices to repeat the paired runs. To recreate the selection, use the following separate commands. Only selected ZIP ranges are requested. Each archive supplies 13 members. The [MIT devkit](https://github.com/decargroup/miluv/tree/399ad46f4e6e88c3c98b40aae33fe8e2c6719cff) provides the [calibration](experiments/paired-inputs/devkit-anchors.yaml) and [notice](experiments/paired-inputs/devkit-LICENSE).

```bash
. tools/env.sh
python experiments/paired-inputs/select_miluv.py oneTagPerRobot_3_random_0 default_3_random_0 cirObstacles_3_random_0
python experiments/paired/simultaneous.py MT-repeat
```

## Phase

[Cao and Dhekne, UTrack3D](https://doi.org/10.5281/zenodo.11496545), CC BY 4.0. The [adapter](src/channel.py) runs the authors’ code after checking the original archive. It reconstructs the experiment in a temporary directory. Review the code before running any external implementation. Additional dropout, order and ambiguity tests are local modifications of the evaluation. No archive of raw phase records or intermediary MATLAB work files is redistributed here.

## Wireless

- [Strohmayer and Kampel, Wallhack1.8k](https://doi.org/10.5281/zenodo.13950918), CC BY 4.0. ESP32-S3 CSI, motion and quiet segments. Fixed scores are checked against different threshold policies.
- [Wen et al., ESP-Fi HAR](https://github.com/AutoSmartGroup/ESP-Fi-HAR/tree/c8bf6aa0d680fa02695c85a82b05e79b3ebb10c4), [dataset terms](provenance/catalog/ESP-Fi-LICENSE.txt), CC BY 4.0. The records contain activity labels. They cannot provide a false-positive rate for a truly empty room. Numerical trial and group identifiers support transfer tests.
- [Dubal, Vispute, Deshmane and Ghumare, Mendeley Data v1](https://doi.org/10.17632/zycty7ksky.1), CC BY 4.0. The schedule shortcut is checked independently of RF features. The source edition, selection and metric are recorded in [Sources](../Evidence/Sources.md).

## Array

[Euchner et al., ESPARGOS-0007 V1](https://doi.org/10.18419/DARUS-4973), CC BY 4.0. [Guide](https://espargos.net/datasets/data/espargos-0007/) and [reference processing](https://github.com/Jeija/ESPARGOS-Passive-ChannelCharting/tree/f17642fc61f637a1ca0e63c5a7cfd3c37d23de53). The reproducible subset has seven recordings including empty and robot controls. The archive includes derived observations, scores, error and missing-output series. The TensorFlow schema comes from [release 2.20.0](https://github.com/tensorflow/tensorflow/tree/v2.20.0/tensorflow/core) with its Apache 2.0 notice. Generate the Python message classes locally using `protoc`. Do this before rerunning chapter 33. The TensorFlow inference package is unnecessary.

```bash
python tools/data.py fetch passive
python tools/data.py schema
```

## Papers

Read the [English source index](../Evidence/Sources.md). Each [reading record](reading/Aura-2019.md) gives the access basis, page or figure, interpretation and limitations. The [annotation index](provenance/reading-index.json) records hashes and rectangles, with no bundled articles. A permitted exact copy and PyMuPDF 1.26.6 can reproduce the annotations. Output is a separate file under `library/annotated`. A different PDF version or existing destination stops the operation.

```bash
python tools/highlight.py
python tools/highlight.py Aura-2019 path/to/aura.pdf
```

Some records are open preprints or technical documents. A landing page, SDK sample, author abstract or device specification is identified by its actual role in the source index. A product example does not constitute validation of the room or a purchase recommendation.

## Bench and holder

Federico Salerno et al., [AR tooltip tracking raw data and processing codes, v2](https://doi.org/10.17632/jxww2xj2dr.2) · [paper](https://doi.org/10.1016/j.compind.2025.104430) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reanalysis of 120 recordings with 36 positions each. The source describes a particular test fixture. Four-control choices, transformations, uncertainty calculations and the hypothetical holder are new here. The [browser input](results/TW-001/fixture.json) retains the attribution and measurements. Source CAD is available from the publisher. The [fetcher](experiments/metrology/fetch.py) verifies 126 files. Use the separate geometry environment described in the [lab guide](README.md#full-lab) for the ray queries.

```bash
. tools/env.sh
m=experiments/metrology
python "$m/fetch.py"
python "$m/fetch.py" --verify
python "$m/paper.py" TP-repeat
python "$m/tables.py" TP-repeat TT-repeat
python "$m/register.py" TF-repeat
python "$m/allsets.py" TG-repeat
python "$m/seats.py" TC-repeat
.geometry/bin/python "$m/access.py" TC-repeat TM-repeat
python "$m/cones.py" TK-repeat TC-repeat TM-repeat
python "$m/margin.py" TR-repeat TC-repeat TM-repeat TK-repeat
```

### Stationary rates and a stereo board

D. Schubert, T. Goll, N. Demmel, V. Usenko, J. Stückler and D. Cremers, [TUM VI, IROS 2018](https://arxiv.org/abs/1804.06120) · [data](https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived rates, Allan statistics, integrated displacements, corner positions and side errors are included. [Stationary drift](../Trials/Stationary%20drift.md) uses all 79,964,381 samples of [the NPY recording](https://cvg.cit.tum.de/tumvi/imu_static/). Its 5.12 GB stream took about 2.16 GB in lossless blocks. Reuse checksummed blocks across runs. Keep the compressed blocks and downloaded packages outside version control. The isolated [AllanTools](https://pypi.org/project/AllanTools/2024.6/) reference check uses the unmodified 2024.6 wheel.

```bash
. tools/env.sh
m=experiments/markers
python "$m/static_source.py"
python "$m/allan_wheel.py"
python "$m/static_allan.py" --check
python "$m/static_allan.py" AV-repeat
python "$m/static_coast.py" AV-repeat BA-repeat
OT_RUN=PL-static python "$m/stationary_plot.py" AV-repeat BA-repeat
```

[Square size](../Trials/Square%20size.md) uses two separate 512-pixel calibration sequences, the camera model and the board description. This reopens the images at the archived detections and scores new refinements against 88 mm. Prepare the local camera libraries from [the image guide](README.md#from-an-image-to-a-delivered-ray) first. Only the four build commands are needed.

```bash
. tools/env.sh
m=experiments/markers
python -m pip install PyYAML==6.0.5
python "$m/tum_fetch.py"
bash "$m/grid.sh"
python "$m/grid_width.py" TV-001 GV-006 YG-repeat
```

### Held-out Wi-Fi activities

Use [ESP-Fi HAR](#wireless), the per-prefix normalization of the original code and the separately installed [aeon implementation](https://github.com/aeon-toolkit/aeon/tree/v1.7.0) of [MiniRocket](https://doi.org/10.1145/3447548.3467231). A validation pass on the archived decisions needs no new packages. A full fit uses its own numerical environment and an amplitude cache. The tree control must reproduce all previous predictions in the joint 741-packet split. Do not use the fitted values as a tool position.

```bash
. tools/env.sh
python experiments/sequence/verify.py results/SQ-001
python tools/data.py fetch esp
python tools/data.py verify esp
python experiments/sequence/cache.py
python3.13 -m venv .runtime/sequence-env
.runtime/sequence-env/bin/python -m pip install -r experiments/sequence/requirements.txt
.runtime/sequence-env/bin/python experiments/sequence/models.py SQ-repeat
python experiments/sequence/verify.py runs/SQ-repeat
```

## Attribution

Unless a source states otherwise, the CC BY 4.0 records above are used with [attribution and license](https://creativecommons.org/licenses/by/4.0/). This study selects, decodes, time-aligns, aggregates and plots records. It adds independent trajectories, controls, fits and scoring where indicated. No original authors endorse these interpretations. The pose solver excerpt, metric code, dictionary and edge implementation have their own [notices](README.md#attribution). Public author credits and component notices remain with the material.
