[English](README.md) | [Русский](README.ru.md) | [**简体中文**](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[交互研究](https://romantrnt.github.io/object-tracking/?lang=zh)    ·    [技术报告](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)    ·    [主版本](https://github.com/romantrnt/object-tracking/tree/main)    ·    [浏览研究资料](https://romantrnt.github.io/object-tracking/research/?lang=zh)

仿真中，**OT-42** 在 3.87 秒离场，20 毫秒后返回。绘图程序直到 4.00 秒才再次收到它的坐标。**OT-17** 始终在绘制。记录每 10 毫秒保留两台设备各自的消息。

在浏览器中从实验日志进入数据文件，查看源代码和已保存的笔记本输出。在正文中回放两台设备的消息或重新计算配准。运行 Python 和打开 Rerun 记录需要本地环境。

[笔记关系图](https://romantrnt.github.io/object-tracking/research/?lang=zh#map) · [笔记本](https://romantrnt.github.io/object-tracking/research/?lang=zh#books) · [文件](https://romantrnt.github.io/object-tracking/research/?lang=zh#files)

[离线回放](vault/lab/replay/index.html) · [从这里开始](vault/Start%20Here.md) · [实验日志](vault/Lab%20Notebook.md) · [资料来源](vault/Evidence/Sources.md) · [复现实验](vault/lab/README.md) · [外部数据](vault/lab/DATA.md)

[**回放两台设备的位姿**](https://romantrnt.github.io/object-tracking/lab.html?lang=zh&trial=visits-first&k=399) · [从 48 个文件到 32 张表](https://github.com/romantrnt/object-tracking/blob/55d8948f153398591bfaacbcddb11201b8139419/docs/bounds.zh-CN.md#visits) · [报告第 77–92 页及对应数据](vault/Evidence/Public%20edition.md)

解压后在浏览器直接打开 **vault/lab/replay/index.html**。拖动时间轴经过 3.87 秒，查看两条消息，再交换离场和留场设备。全部 14 个记录均可离线查看。

![两条射线和两台设备各自的输出状态](vault/lab/results/PL-005/figures/room-pair-ZH.svg)

*DP-001 · 合成回放，第 4.27 秒。ID 后的数字是入场次数。浅色线条表示记录中稍后的笔迹。只有当前有效的样本才能绘制。墙面位于 Y = 10 米。*

## 打开工作区

1. [下载 research 分支](https://github.com/romantrnt/object-tracking/archive/refs/heads/research.zip)并解压，或用 Git 获取。保留原有目录结构。
2. 在 Obsidian 中选择**打开本地仓库**，指定 **vault/** 文件夹，再打开 **Start Here**。英文笔记使用标准链接和本地图表，无需第三方插件。
3. 在浏览器中使用下表。GitHub 可以打开 Markdown 链接，双括号内的链接和嵌入图表请在 Obsidian 中查看。

```bash
git clone --depth 1 --single-branch --branch research https://github.com/romantrnt/object-tracking.git object-tracking-research
cd object-tracking-research/vault/lab
python3 run.py verify
python3 experiments/paired/test_wire.py
```

两项检查只需 Python 3.11 或更高版本的标准库。请先检查再编辑。第一项验证校验和与链接，第二项检验身份、时间和几何关系。在 Linux 中可继续于同一目录执行独立数值复现。

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python run.py smoke
python run.py pair
```

第一项数值检查重新计算遮挡时的 128 个误差峰值。测距无偏时，32 次试验中仅 **1 次**的尖端最大误差未超过 20 毫米。第二项检查 25,600 条带有设备 ID 的消息。完整的双设备实验见实验室指南。

## 选择研究问题

| 问题 | 笔记 | 数据与代码 |
|---|---|---|
| 接收端如何区分设备？ | [设备 ID、会话、位姿时间、开关与笔画](vault/Methods/Device%20identity.md) | [wire.py](vault/lab/experiments/paired/wire.py) |
| 一台设备离开后，另一台能继续工作吗？ | [双设备与单设备对照](vault/Trials/Two%20independent%20outputs.md) | [DP-001](vault/lab/results/DP-001/parity.csv) |
| 交叉时还能识别光学编码吗？ | [曝光、身份与几何拟合](vault/Trials/Optical%20code%20budget.md) | [OpenCV · AprilTag](vault/lab/experiments/markers/transfer.md) |
| 哪些结果能按时显示？ | [排队代价与 10 毫秒预测](vault/Methods/Presentation%20time.md) | [DX-001](vault/lab/results/DX-001/summary.csv) |
| 房间坐标系是否准确？ | [4 个控制点与 27 个独立检验点](vault/Methods/Check%20points.md) | [GR-001](vault/lab/results/GR-001/expected.csv) |
| 坐标系选择有多大影响？ | [4,320 次实测尖端定位](vault/Methods/Three%20touches.md) | [TF-001](vault/lab/results/TF-001/paired.csv) |
| 探针能进入每个球窝吗？ | [基准件与标称间隙](vault/Trials/Shaft%20clearance.md) | [TR-001](vault/lab/results/TR-001/robust.csv) |
| 校准时效有多重要？ | [静止记录 111 小时](vault/Trials/Stationary%20drift.md) | [BA-001](vault/lab/results/BA-001/stats.csv) |
| 更精细的拟合有帮助吗？ | [离焦与实测 88 毫米网格](vault/Trials/Blur%20at%20the%20wall.md) | [YG-001](vault/lab/results/YG-001/matched.csv) |
| 无线电能辨别设备身份吗？ | [两个匿名回波](vault/Evidence/Anonymous%20motion.md) | [BR-001](vault/lab/results/BR-001/anonymous.csv) |
| 数据包顺序有多重要？ | [32 组未见场地与参与者](vault/Trials/Packet%20order.md) | [SQ-001](vault/lab/results/SQ-001/pairs.csv) |
| Wi-Fi 信号有帮助吗？ | [跨房间迁移与全局停用的代价](vault/Evidence/Radio%20images.md) | [PC-001](vault/lab/results/PC-001/summary.csv) |
| 还有哪些项目需要实测？ | [独立参考、重新安装、丢失与恢复](vault/Evidence/Field%20protocol.md) | [SYNTHETIC](vault/lab/results/field/observations-SYNTHETIC.csv) |

[JupyterLab 各章](vault/lab/notebooks/00-Index.ipynb) · [软件实景截图](vault/Instrument%20gallery.md) · [Rerun 记录](vault/lab/results/PL-002/rerun/pair.rrd) · [MuJoCo、Rerun 和 WASM](vault/lab/README.md#instruments)

## 分支内容

日志按时间记录工作，区分历史复核、新的合成试验和外部测量的重新分析。20 毫米是最大误差目标，墙面 50 毫米是探索性阈值。两者均未通过实机验证。

便携副本包含代码、计算数据、已执行的笔记本、场景、图表、记录和日志。原始数据集、第三方论文和部分大型记录请从发布方获取。文献卡标出页码和条件。使用获准的同版本 PDF 可在本地还原高亮。请保留来源署名并遵守各自条款。

[固定基线 5e98fcf](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) · [副本差异](vault/lab/history/README.md) · [下载与核验](vault/lab/DATA.md) · [署名](vault/lab/README.md#attribution)
