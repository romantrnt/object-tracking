[**English**](README.md) | [Русский](README.ru.md) | [简体中文](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[Interactive study](https://romantrnt.github.io/object-tracking/?lang=en)    ·    [Technical report](https://romantrnt.github.io/object-tracking/Object-Tracking-EN.pdf)    ·    [Main edition](https://github.com/romantrnt/object-tracking/tree/main)    ·    [Browse the research](https://romantrnt.github.io/object-tracking/research/?lang=en)

In the two-device simulation, **OT-42** leaves at 3.87 s. It returns 20 ms later, but the drawing application receives no coordinates until 4.00 s. **OT-17** keeps drawing. The recording includes both pose messages at each 10 ms step.

Use the browser to follow a run from the journal to its data, read code and inspect saved notebook outputs. Replay both devices or recompute registration in the study. Run Python and open native recordings locally.

[Note graph](https://romantrnt.github.io/object-tracking/research/?lang=en#map) · [Notebooks](https://romantrnt.github.io/object-tracking/research/?lang=en#books) · [Files](https://romantrnt.github.io/object-tracking/research/?lang=en#files)

[Offline replay](vault/lab/replay/index.html) · [Start Here](vault/Start%20Here.md) · [Laboratory journal](vault/Lab%20Notebook.md) · [Sources](vault/Evidence/Sources.md) · [Reproduce](vault/lab/README.md) · [External data](vault/lab/DATA.md)

[**Replay both pose streams**](https://romantrnt.github.io/object-tracking/lab.html?lang=en&trial=visits-first&k=399) · [How 48 inputs become 32 tables](https://github.com/romantrnt/object-tracking/blob/55d8948f153398591bfaacbcddb11201b8139419/docs/bounds.md#visits) · [Report pages 77–92 and their data](vault/Evidence/Public%20edition.md)

After extraction open **vault/lab/replay/index.html** directly. Drag the clock across 3.87 s, open both messages and reverse which instrument leaves. All fourteen recordings work offline.

![Two rays and the separate output of each instrument](vault/lab/results/PL-005/figures/room-pair-EN.svg)

*DP-001 · Synthetic replay at 4.27 s. The number after each ID counts visits. Faint traces show later recorded strokes. Only current samples draw. The wall lies at Y = 10 m.*

## Open the workspace

1. [Download the research branch](https://github.com/romantrnt/object-tracking/archive/refs/heads/research.zip) and extract it, or use Git. Keep the folder structure intact.
2. In Obsidian choose **Open folder as vault** and select **vault/**. Open **Start Here**. The English research notes use standard links and local figures. Community plugins are optional.
3. In a browser use the table below. GitHub renders the Markdown links. Obsidian resolves the double brackets and embedded figures.

```bash
git clone --depth 1 --single-branch --branch research https://github.com/romantrnt/object-tracking.git object-tracking-research
cd object-tracking-research/vault/lab
python3 run.py verify
python3 experiments/paired/test_wire.py
```

Both checks use the Python 3.11+ standard library. Run before editing. The first verifies checksums and links. The second challenges identity, time and geometry. For an independent numerical replay on Linux, continue in the same directory.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python run.py smoke
python run.py pair
```

The first numerical check recomputes 128 blackout peaks. With clean ranges, only **1 of 32** trials stayed within a maximum 20 mm tip error. The next check reads 25,600 addressed messages. See the laboratory guide for the full paired run.

## Choose a question

| Question | Read in the vault | Inspect |
|---|---|---|
| Can the receiver distinguish the tools? | [Device ID, visit, pose time, trigger and stroke](vault/Methods/Device%20identity.md) | [wire.py](vault/lab/experiments/paired/wire.py) |
| Can one tool leave without stopping the other? | [Paired versus solo schedules](vault/Trials/Two%20independent%20outputs.md) | [DP-001](vault/lab/results/DP-001/parity.csv) |
| Can an optical code survive a crossing? | [Exposure, identity and geometric fit](vault/Trials/Optical%20code%20budget.md) | [OpenCV · AprilTag](vault/lab/experiments/markers/transfer.md) |
| What reaches the display? | [Queue cost and a 10 ms forecast](vault/Methods/Presentation%20time.md) | [DX-001](vault/lab/results/DX-001/summary.csv) |
| Is the room frame right? | [Four controls, 27 independent targets](vault/Methods/Check%20points.md) | [GR-001](vault/lab/results/GR-001/expected.csv) |
| How much does a change of frame cost? | [4,320 measured tip placements](vault/Methods/Three%20touches.md) | [TF-001](vault/lab/results/TF-001/paired.csv) |
| Can the shaft reach each seat? | [Measured fixture and nominal clearance](vault/Trials/Shaft%20clearance.md) | [TR-001](vault/lab/results/TR-001/robust.csv) |
| What does calibration age cost? | [111 hours at rest](vault/Trials/Stationary%20drift.md) | [BA-001](vault/lab/results/BA-001/stats.csv) |
| Does a sharper fit help? | [Defocus and the real 88 mm grid](vault/Trials/Blur%20at%20the%20wall.md) | [YG-001](vault/lab/results/YG-001/matched.csv) |
| Can radio name the tool? | [Two anonymous reflections](vault/Evidence/Anonymous%20motion.md) | [BR-001](vault/lab/results/BR-001/anonymous.csv) |
| Does packet order matter? | [32 unseen site and participant pairs](vault/Trials/Packet%20order.md) | [SQ-001](vault/lab/results/SQ-001/pairs.csv) |
| Would a Wi-Fi signal help? | [Room transfer and the cost of a shared veto](vault/Evidence/Radio%20images.md) | [PC-001](vault/lab/results/PC-001/summary.csv) |
| What still needs hardware? | [Reference, remount, loss and recovery](vault/Evidence/Field%20protocol.md) | [SYNTHETIC](vault/lab/results/field/observations-SYNTHETIC.csv) |

[JupyterLab chapters](vault/lab/notebooks/00-Index.ipynb) · [Real application views](vault/Instrument%20gallery.md) · [Rerun recording](vault/lab/results/PL-002/rerun/pair.rrd) · [MuJoCo, Rerun and WASM](vault/lab/README.md#instruments)

## What travels with this branch

The notebook follows new work in order. It distinguishes reconstructed history, first-party synthetic tests and reanalysis of external measurements. The 20 mm maximum remains a demanding target. The 50 mm wall budget is exploratory. Neither is certified on hardware.

The portable copy includes code, calculated data, executed notebooks, scenes, figures, recordings and logs. Obtain source archives, third-party papers and optional heavy recordings from their publishers. Each reading record locates the evidence. Exact matching permitted PDFs can be highlighted locally. Keep third-party attribution and terms with each source.

[Pinned baseline 5e98fcf](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) · [Archive differences](vault/lab/history/README.md) · [Fetch and verification](vault/lab/DATA.md) · [Attribution](vault/lab/README.md#attribution)
