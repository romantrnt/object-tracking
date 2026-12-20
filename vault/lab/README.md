*Object Tracking    /    Laboratory    ·    [Research branch](../../README.md)    ·    [Start Here](../Start%20Here.md)    ·    [Data access](DATA.md)    ·    [Provenance](history/README.md)*

# What lands on the wall?

Open [the notebooks](notebooks/00-Index.ipynb) for calculations or the [instrument gallery](../Instrument%20gallery.md) for actual sessions. Download the branch before opening binary files. All commands below start in **`vault/lab`**. Use an unmodified checkout for checksums and a new run ID for each new calculation. The shell examples target Linux. Python scripts require assertions enabled.

## First checks

```bash
python3 run.py verify
python3 experiments/paired/test_wire.py
```

Python 3.11 or later suffices for these checks. The first checks the archive, note graph and four sets of 32 peak errors. The second challenges per-device ownership, message order, clocks, visit changes and the forward ray on a finite wall. Neither opens the network. Obsidian can update its local preferences, so they are outside the immutable file inventory. Editing a covered note or saving new notebook outputs deliberately invalidates its original hash.

## Numerical lab

Python 3.13 was used for the numerical work. Start a local environment and install the [three primary dependencies](requirements-core.txt). The recorded scientific package versions and development tools are in [environment.json](provenance/environment.json).

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python run.py smoke
python run.py core repeat-01
python run.py check-run repeat-01
python run.py pair
```

- `smoke` regenerates 128 peaks from synthetic disturbances, seed 6319, with a square-root error-state filter. The four archived medians are about 53.11, 31.00, 332.97 and 35.35 mm. These are per-run peak **tip** errors over the same blackout. Only one of 32 clean-range trials stayed within the 20 mm maximum. See [all draws](results/chain/draws.csv).
- `core` repeats the onset, timing, recovery, geometry, fault, refit and navigation calculations and reuses the two browser exports. The full lab below regenerates the browser observations too.
- `pair` checks the [protocol](experiments/paired/wire.py), both solo configurations, shared dispatch, and 25,600 addressed messages in [DP-001](results/DP-001). The [independent reader](experiments/paired/inspect_stream.py) reconstructs the axis, rigid tip and bounded wall hit. It also checks withheld geometry and stroke gaps against explicit device IDs, including negative controls with intentionally incorrect assignment.
- `python run.py pair DP-repeat` generates all 66 paired and solo schedules, compares five tables and verifies the new stream. This is a longer calculation. Then use `python run.py check-run DP-repeat`. The frozen MILUV timing trace is sufficient. The radio values are synthetic.

## Full lab

Install the [research stack](requirements.txt) in the active virtual environment for JupyterLab, Rerun, MuJoCo, OpenCV, MCAP and full analysis. For fresh geometry and the older report build, keep the two secondary Python environments separate. The older report uses a different numerical stack.

```bash
python -m pip install -r requirements.txt
python run.py test
bash open.sh index
```

The [38 notebook series](notebooks/00-Index.ipynb) includes `00` and 37 chapters. Each saved notebook has outputs. Selecting **Restart Kernel and Run All Cells** recalculates that chapter. See [the data table](DATA.md) before a chapter that reopens measurements. Run JupyterLab from this environment so the `python3` kernel uses the installed libraries. To retain the hash of this edition, duplicate a notebook beside the original before editing it.

For the entire [119-step plan](tools/plan.tsv), the external system tools are Git, Bash, tar, curl, Rust/Cargo with `wasm32-unknown-unknown`, Node.js, npm, Chromium, Poppler's `pdftotext`, GNU Octave CLI, 7-Zip (`7z`), UnRAR and Protocol Buffers (`protoc`). Chromium defaults to `/usr/bin/chromium`. Set `CHROMIUM` for another executable. Review [the source groups](DATA.md) and the UTrack3D source adapter before running the full plan. The pin is checked with Git, then rebuilt under a temporary directory.

```bash
python3.13 -m venv .repro
.repro/bin/python -m pip install -r requirements-reference.txt
python3.13 -m venv .geometry
.geometry/bin/python -m pip install -r requirements-geometry.txt
npm install --ignore-scripts --no-audit --no-fund
rustup target add wasm32-unknown-unknown
mkdir -p .runtime
git clone --no-checkout https://github.com/romantrnt/object-tracking.git .runtime/original
git -C .runtime/original checkout --detach 5e98fcf37e4c6dd621b0ee91a004971c18347181
python tools/data.py fetch all
python tools/data.py schema
python tools/data.py verify all
python run.py full lab-001
python run.py check-run lab-001
python tools/compare_archive.py runs/lab-001
node tools/check_offline.cjs
```

On the recorded toolchain, [the portable replay](../Journal/82%20Another%20directory.md) reproduced all 143 NPZ files, 56 figures and 300 CSVs exactly. The other two CSVs have host timing fields. `tools/compare_archive.py` is a strict same-environment check. Plot and compression libraries may render equivalent content differently across platforms. The comparison of MCAP records is semantic and includes both clocks. `tools/check_offline.cjs` uses Chromium without a network connection.

Do not repeat the clone if the matching original already exists. If you already have compatible tools, `OT_GEOMETRY_PYTHON` and `OT_BASELINE_BIN` select them. The full run writes `execution.json`, logs, output tables, figures, 10 recordings, 38 notebooks, a validation record and a manifest under `runs/lab-001`. It validates the exact checked-out files and the embedded executable, then compares the two WASM exports and the independent trajectory numerically. Compiler versions can change bytes. Timing and file hashes of new recordings are machine dependent. No GUI screenshots are part of the unattended equality test. The original [122-step release](provenance/OT-002.json) is preserved separately.

## Instruments

| Open from this directory | Inspect |
|---|---|
| `bash open.sh simulator` | Offline Rust/WASM experiment at 4.098 s. Export the CSV. Step to 4.118 s. |
| `bash open.sh jupyter-01` | Reconstruct the first 100 ms against the browser output. |
| `bash open.sh jupyter-10` | Check MCAP sequence and receipt times against the saved ledger. |
| `bash open.sh rail`, `pivot`, `cradle` or `balance` | MuJoCo Studio. Compare mechanical constraints and sensor readings. |
| `bash open.sh pair` | Native Rerun. Watch the two visits, loss of the beam and the return. |
| `bash open.sh fixed-gain`, `four-streams`, `rr-pivot`, `rr-cradle`, `centroids`, `twins`, `block`, `order` or `passive` | Native recordings at their original times. |
| `bash open.sh --check pair` | Resolve the entry without launching the viewer. |
| `OT_RUN=lab-001 bash open.sh jupyter-10` | Open the freshly rebuilt chapter. |

The [flight recording](DATA.md#util) requires the authors' external data. Obsidian handles notes and figures. A browser opens [the offline file](reference/simulator.html). The CSVs, MCAP and NumPy files remain usable without a GUI. The lab never accesses local radios or cameras.

## Shared room

Read the [device contract](../Methods/Device%20identity.md) and [design](experiments/paired/design.md) before interpreting a good pose. Use the [capture ledger](results/DP-001/visits-first/channels.csv) and [addressed output](results/DP-001/visits-first/poses.jsonl.gz) to compare packet ownership and delivered status. The synthetic label binding can be wrong even when the JSON is valid.

```bash
. tools/env.sh
python experiments/paired/crossing.py DC-repeat
python experiments/paired/statistics_pairs.py results/DP-001 runs/DC-repeat runs/DS-repeat
python experiments/paired/render.py DX-repeat
python experiments/paired/delivery.py DT-repeat
```

The last command measures host service times. Use an otherwise quiet machine to interpret them. The [saved deadlines](results/DT-001) combine measured software cost with a modeled transport. No device was timed end-to-end. [Replay storage](experiments/retention/design.md) has a separate timing study.

## Image measurements

The archived decoded corners can be fitted directly with Python and OpenCV. Start from [the marker comparison](../Trials/Optical%20code%20budget.md). To regenerate the actual detections, the local build uses Git, a C toolchain, CMake and Ninja. It checks the AprilTag revision and produces a private shared library under `.runtime`. It does not install it system-wide.

```bash
. tools/env.sh
python experiments/markers/measure.py
python experiments/markers/measure.py MI-001 MG-repeat
python experiments/markers/photo.py MW-001 MP-repeat
python experiments/markers/edge.py MW-001 ME-repeat
python experiments/markers/compare.py MF-repeat MP-repeat ME-repeat
```

To render every exposure and call the original readers again, run the following separately. Full-resolution decoding is CPU intensive. The three-exposure probe validates wiring quickly. An image hash must match before a stored detection is combined with regenerated pixels.

```bash
bash experiments/markers/setup.sh
python experiments/markers/images.py MI-probe --probe
python experiments/markers/counter.py MC-repeat
python experiments/markers/images.py MI-repeat
bash experiments/markers/windows.sh MI-repeat repeat:2:1:april
```

This compares ideal coded targets at timed synthetic poses. A small residual cannot authorize painting. Use the [transfer plan](experiments/markers/transfer.md), the [calibration checks](../Study%20design.md) and the [physical protocol](../Evidence/Field%20protocol.md) to separate different failure modes.

## Two devices and four controls

Start with `bash open.sh replay` or [open the local player](replay/index.html) after extraction. At 3.99 s compare the missing wire coordinates with the internal estimate. The next eligible position begins a fresh stroke. The second panel recomputes rigid fits for a selected set of four seats. The browser reads the same [14 recordings](results/WB-001) and [fixture](results/TW-001/fixture.json) as these checks. Run in `vault/lab`.

```bash
python replay/build.py
node tools/check_geometry.cjs results results/TW-001/fixture.json replay/web/geometry.js
npm install --ignore-scripts --no-audit --no-fund
node tools/check_replay.cjs replay/index.html
```

The Python command rebuilds the page in memory and compares the bytes. The geometry command checks all 9,690 system and layout scores and 40 clearance limits. The browser test needs local Chromium. See [the measured files](../Methods/Three%20touches.md), [fit uncertainty](../Methods/Check%20points.md), [whole-room signals](../Trials/One%20signal%20for%20two%20tools.md) and [the clearance model](../Trials/Shaft%20clearance.md).

```bash
. tools/env.sh
python experiments/paired/cue_pair.py PG-001 PC-repeat
python experiments/paired/registration.py GH-001 GR-repeat
python experiments/paired/directions.py BR-repeat
python experiments/sequence/verify.py results/SQ-001
```

The alarm and registration steps score the archived inputs. Regenerate those inputs first with `python experiments/paired/display_cache.py PG-new` or `python experiments/paired/guard.py GH-new` and pass the new ID to the corresponding command. The [direct and anonymous path tests](../Evidence/Anonymous%20motion.md) generate their own motion. The final check uses only the standard library and tests 20,124 decisions against the split and baseline. See [packet order](../Trials/Packet%20order.md) before interpreting activity labels as positions.

### From an image to a delivered ray

These runs use measured software costs on synthetic stereo views. They work from the archived camera results. The filters process the separate schedules and score the actual presentation time. Each full run uses 32 draws and can take several minutes.

```bash
. tools/env.sh
python experiments/paired/image_chain.py YA-001 XE-repeat --width
python experiments/paired/image_chain.py YA-002 XE-other --width
```

[Defocus and motion](../Trials/Blur%20at%20the%20wall.md) give different results. To recompute the actual image fits and service times locally, use the [camera study](experiments/markers/width.md) and the following commands. Timing results depend on the machine and load.

```bash
. tools/env.sh
m=experiments/markers
bash "$m/setup.sh"
bash "$m/quick.sh"
bash "$m/blur.sh"
bash "$m/focus.sh"
python "$m/focus.py"
python "$m/adapt_bench.py" XR-001 XB-001 YA-new
python "$m/adapt_bench.py" XR-001 XB-001 YA-other --holdout
```

For actual measurement replays see [bench, board and stationary sensor](DATA.md#bench-and-holder). The 111 h log checks noise scales. Its integrated positions are computed under known stillness. No room-scale hardware was qualified.

## Attribution

The research project links to its [pinned source](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) and [published comparison](https://github.com/romantrnt/object-tracking/tree/a1b4f0b02a072add1b7d21f3f60de26fedce2664). Third-party components retain their own terms. See [Computer Modern Unicode](reference/FONT-LICENSE.txt), [D-POINT](src/dpoint_solver.py), [SemPose-Fi metric](src/sem_metrics.py), [MILUV devkit](experiments/paired-inputs/devkit-LICENSE), [AprilTag](experiments/markers/APRILTAG-LICENSE.md), [TAS edge objective](experiments/markers/TAS-LICENSE) and [measurement credits](DATA.md). Measurement records have been selected, synchronized, re-scored, transformed and plotted. Sources and derived outputs are distinguished throughout. No blanket license is asserted for third-party work.
