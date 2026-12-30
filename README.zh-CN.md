[English](README.md) | [Русский](README.ru.md) | [**简体中文**](README.zh-CN.md)

<img src="docs/figures/mark.png" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=zh)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)

两台设备、一个房间，还有遮挡视线的人。本研究考察光学观测消失后，如何保持每台工具各自的尖端、射线与笔画，以及需要什么证据才能支持**尖端三维最大误差不超过 20 毫米**的要求。

[**打开交互实验**](https://romantrnt.github.io/object-tracking/?lang=zh) · [阅读 92 页报告](dist/Object-Tracking-ZH.pdf) · [研究地图与笔记本](https://romantrnt.github.io/object-tracking/research/?lang=zh)

![Room geometry](docs/figures/room.png)

*建议的房间几何：九个观测节点与一台带姿态的工具。这是参考布局，并非已验证的硬件安装。*

<a name="first-look"></a>

## 从一个缺失的点开始

将[双设备回放](https://romantrnt.github.io/object-tracking/?lang=zh#pair)停在 **3.99 秒**。OT-17 继续绘制；OT-42 没有可用的尖端，因此输出消息不含尖端坐标。前进一步，OT-42 在 4.00 秒开始新的笔画。

展开场景下方的两条消息。设备 ID、访问批次、时间戳与有效性彼此独立。让曲线更平滑，并不能让缺失或过期的位姿变得有效。

![遮挡与恢复期间，两台设备保持独立时间线](docs/figures/visits.png)

[回放并检查消息](https://romantrnt.github.io/object-tracking/?lang=zh#pair) · [选择四个配准点](https://romantrnt.github.io/object-tracking/?lang=zh#fixture)

<a name="measurement-path"></a>

## 沿时间线追踪一次测量

在光学与无线电更新之间，IMU 推进状态估计。迟到的测量应先校正其测量时刻的状态，再重放中间的运动。计算投射到墙面的落点时，还需要单独考虑显示时刻。

![测量时刻与数据包到达时刻不同](docs/figures/capture.png)

本仓库区分**位姿估计**、**是否允许输出点**和**墙面投影**。三者的失败方式并不相同。只有评分器知道参考运动；接收器依据测量历史作出决定。

[查看四路数据](https://romantrnt.github.io/object-tracking/?lang=zh#chain) · [时序方法](docs/timing.md) · [Rust 模型](src/lib.rs)

<a name="evidence"></a>

## 实验能够说明什么

| 实验 | 观测结果 | 结论边界 |
|---|---|---|
| 双设备回放 | 16 组双设备与单设备比较在固定输出时隙完全一致。 | 合成运动；ID 本身不能证明物理身份绑定。 |
| 基线场景中光学观测中断两秒 | 尖端误差峰值 **330.9 毫米**，墙面误差峰值 **658.0 毫米**。 | 12 秒内的 6,001 个样本。停止输出仍然构成笔画中断。 |
| 四路数据，32 组配对噪声 | 无偏测距将尖端峰值误差中位数从 **53.11 降至 31.00 毫米**。只有一次运行在整个遮挡区间满足 20 毫米。 | 一条指定的合成轨迹，并非整个房间的精度保证。 |

所提系统**尚无经过确立的物理性能保证**。公开台架、光学、IMU 与无线电记录分别分析。现实中只要有一次误差超过所要求的最大值，就不能通过要求。

[完整研究指南](docs/STUDY.zh-CN.md)保留所有实验推导、图表与数值结果，阅读索引将每个问题对应到 PDF 页码、代码和数据。可继续阅读[测量条件与许可](docs/bounds.md)、[现场验证流程](docs/fieldwork.md)或 [CSV 模板](docs/observations.csv)。

<a name="where-to-start"></a>

## 选择下一个问题

| 想了解的问题 | 入口 |
|---|---|
| 为什么迟到的测距仍会改变当前估计 | [四路实验](https://romantrnt.github.io/object-tracking/?lang=zh#chain) · [方法与数据](docs/chain.md) |
| 相同观测预算下，更多视角有什么作用 | [四条射线](https://romantrnt.github.io/object-tracking/?lang=zh#rays) · [受控比较](docs/comparison.md) |
| 一致的标定偏差会怎样 | [配准求解器](https://romantrnt.github.io/object-tracking/?lang=zh#fixture) · [120 个实测文件与独立检查点](docs/room_trials.py) |
| 怎样从结论追溯到保存的运行记录 | [研究阅读器](https://romantrnt.github.io/object-tracking/research/?lang=zh) · [Obsidian 分支](https://github.com/romantrnt/object-tracking/tree/research) |

阅读器展示笔记本中保存的结果，不在浏览器里执行 Python。[阅读器的构建与导航](catalog/README.md)。

<a name="build-and-reproduce"></a>

## 在本地复现

浏览器研究页面需要带 WebAssembly 目标的 Rust 与 Python 3。在仓库根目录运行：

```sh
rustup target add wasm32-unknown-unknown
cargo test --locked
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

打开静态服务器给出的本地地址，并同时保留 `dist/` 中的 `index.html` 与 `lab.html`。研究阅读器需要[单独构建](catalog/README.md#build-the-reader)。要重新生成数值实验、图表和三种语言的报告，请安装[固定版本的 Python 依赖](docs/requirements.txt)，再运行 `sh docs/reproduce.sh`；完整流程还需要 Node.js。

[完整研究指南](docs/STUDY.zh-CN.md) · [引用](CITATION.cff) · [来源](sources.json) · [材料使用条件](docs/bounds.md)

<details>
<summary>完整参考目录</summary>

<a name="阅读索引"></a>
[阅读索引](docs/STUDY.zh-CN.md#阅读索引)

<a name="399-秒时哪条笔画继续"></a>
[3.99 秒时哪条笔画继续？](docs/STUDY.zh-CN.md#399-秒时哪条笔画继续)

<a name="配准检验"></a>
[配准检验](docs/STUDY.zh-CN.md#配准检验)

<a name="两次测距之间发生了什么"></a>
[两次测距之间发生了什么？](docs/STUDY.zh-CN.md#两次测距之间发生了什么)

<a name="每次只用四条射线九台相机有什么用"></a>
[每次只用四条射线，九台相机有什么用？](docs/STUDY.zh-CN.md#每次只用四条射线九台相机有什么用)

<a name="无线电何时有帮助"></a>
[无线电何时有帮助？](docs/STUDY.zh-CN.md#无线电何时有帮助)

<a name="相同记录两种运动"></a>
[相同记录，两种运动](docs/STUDY.zh-CN.md#相同记录两种运动)

<a name="遮挡解除后位置是否恢复"></a>
[遮挡解除后位置是否恢复？](docs/STUDY.zh-CN.md#遮挡解除后位置是否恢复)

<a name="两秒内的五十次校正"></a>
[两秒内的五十次校正](docs/STUDY.zh-CN.md#两秒内的五十次校正)

<a name="一个可穿戴模块能带来什么"></a>
[一个可穿戴模块能带来什么？](docs/STUDY.zh-CN.md#一个可穿戴模块能带来什么)

<a name="把笔画反过来会怎样"></a>
[把笔画反过来会怎样？](docs/STUDY.zh-CN.md#把笔画反过来会怎样)

<a name="何时可以恢复输出"></a>
[何时可以恢复输出？](docs/STUDY.zh-CN.md#何时可以恢复输出)

<a name="wi-fi-能感知什么"></a>
[Wi-Fi 能感知什么？](docs/STUDY.zh-CN.md#wi-fi-能感知什么)

<a name="遮挡后的前-98-毫秒"></a>
[遮挡后的前 98 毫秒](docs/STUDY.zh-CN.md#遮挡后的前-98-毫秒)

<a name="从物体结构到房间几何"></a>
[从物体结构到房间几何](docs/STUDY.zh-CN.md#从物体结构到房间几何)

<a name="两条红外光路"></a>
[两条红外光路](docs/STUDY.zh-CN.md#两条红外光路)

<a name="两秒遮挡的影响"></a>
[两秒遮挡的影响](docs/STUDY.zh-CN.md#两秒遮挡的影响)

<a name="从位姿到墙面"></a>
[从位姿到墙面](docs/STUDY.zh-CN.md#从位姿到墙面)

<a name="复现实验"></a>
[复现实验](docs/STUDY.zh-CN.md#复现实验)

</details>
