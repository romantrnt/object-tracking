[English](README.md) | [Русский](README.ru.md) | [**简体中文**](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=zh)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)

两台同型设备可以任意顺序进入 10 × 10 米的房间。每台都要能独立工作，交叉时保持各自的射线，返回时也不能打断另一条笔画。当人或织物挡住视线时，能否让**每台设备的尖端三维最大误差保持在 20 毫米以内**？

[打开实验](https://romantrnt.github.io/object-tracking/?lang=zh) · [查看恢复首帧](https://romantrnt.github.io/object-tracking/?lang=zh&case=blackout&focus=return) · [中文技术报告，共 92 页](dist/Object-Tracking-ZH.pdf) · [事件数据](docs/events.json)

[**回放两路输出**](https://romantrnt.github.io/object-tracking/?lang=zh#pair) · [选择四个配准点](https://romantrnt.github.io/object-tracking/?lang=zh#fixture) · [浏览研究资料](https://romantrnt.github.io/object-tracking/research/?lang=zh) · [Obsidian 仓库](https://github.com/romantrnt/object-tracking/tree/research)

![九个节点的空间分布](docs/figures/room-ZH.png)

两条光路同时中断两秒时，基线模型未达到精度要求。另行分析了视线恢复、UWB 与 Wi-Fi 的公开实测记录。所提系统仍需在房间中独立验证。

## 阅读索引

| 问题 | 交互图 | 报告 | 数据与方法 |
|---|---|---|---|
| IMU 测到什么？ | [传感器内部](https://romantrnt.github.io/object-tracking/?lang=zh#imu) | [49–51](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=49) | [studies.rs](src/studies.rs) |
| 零加速度时还能移动吗？ | [三条曲线](https://romantrnt.github.io/object-tracking/?lang=zh#integrate) | [52](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=52) | [chain.md](docs/chain.md) |
| 遮挡后收到什么？ | [四路输入](https://romantrnt.github.io/object-tracking/?lang=zh#chain) | [53–54](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=53) | [chain.csv](docs/chain.csv) |
| 预测何时会有害？ | [30 毫秒后的落点](https://romantrnt.github.io/object-tracking/?lang=zh#display) | [55–56](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=55) | [chain.json](docs/chain.json) |
| 红外光如何传播？ | [两条光路](https://romantrnt.github.io/object-tracking/?lang=zh#infrared) | [7](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=7), [28](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=28) | [optical-trials.json](docs/optical-trials.json) |
| 遮挡时如何校正位置？ | [时序](https://romantrnt.github.io/object-tracking/?lang=zh#fusion) | [31–33](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=31) | [timing.md](docs/timing.md) |
| 何时恢复输出？ | [前六次更新](https://romantrnt.github.io/object-tracking/?lang=zh#restart) | [39](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=39) | [restart.csv](docs/restart.csv) |
| 增加视角有何作用？ | [四条射线](https://romantrnt.github.io/object-tracking/?lang=zh#rays) | [40–43](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=40) | [comparison.md](docs/comparison.md) |
| 测距何时产生负面影响？ | [测距偏差](https://romantrnt.github.io/object-tracking/?lang=zh#nlos) | [44–46](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=44) | [inertial.md](docs/inertial.md) |
| 时间偏差如何影响落点？ | [时钟偏差](https://romantrnt.github.io/object-tracking/?lang=zh#skew) | [47](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=47) | [trials.json](docs/trials.json) |
| 两种运动能否产生相同记录？ | [两条射线](https://romantrnt.github.io/object-tracking/?lang=zh#twins) | [57–59](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=57) | [opposite.csv](docs/opposite.csv) |
| 静止跟踪器恢复后会回到原点吗？ | [实测恢复](https://romantrnt.github.io/object-tracking/?lang=zh#returns) | [60](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=60) | [returns.csv](docs/returns.csv) |
| 这个位姿有多新？ | [位姿查询](https://romantrnt.github.io/object-tracking/?lang=zh#runtime) | [61–62](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=61) | [pose-policy.csv](docs/pose-policy.csv) |
| 门限何时接受错误测距？ | [残差检验](https://romantrnt.github.io/object-tracking/?lang=zh#masking) | [63–64](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=63) | [boundaries.py](docs/boundaries.py) |
| 如何利用同样的 50 次更新？ | [相同预算](https://romantrnt.github.io/object-tracking/?lang=zh#budgets) | [65–66](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=65) | [budgets.csv](docs/budgets.csv) |
| 一个可穿戴模块有何帮助？ | [移动参考系](https://romantrnt.github.io/object-tracking/?lang=zh#relative) | [67–69](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=67) | [bridge.csv](docs/bridge.csv) |
| 路径倒置后评分会变吗？ | [无线电路径](https://romantrnt.github.io/object-tracking/?lang=zh#order) | [70–71](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=70) | [order.csv](docs/order.csv) |
| 哪些错误绕过了屏蔽？ | [恢复](https://romantrnt.github.io/object-tracking/?lang=zh#reentry) | [72](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=72) | [reentry.csv](docs/reentry.csv) |
| 换链路还能检测运动吗？ | [更换链路](https://romantrnt.github.io/object-tracking/?lang=zh#channel) | [73–74](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=73) | [links-csi.csv](docs/links-csi.csv) |
| 空房间里 Wi-Fi 会给出什么位置？ | [四组阵列](https://romantrnt.github.io/object-tracking/?lang=zh#prism) | [75–76](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=75) | [prism.csv](docs/prism.csv) |
| 只有一个设备返回时怎么办？ | [交叉与恢复](https://romantrnt.github.io/object-tracking/?lang=zh#visits) | [77–81](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=77) | [replay.csv](docs/replay.csv) |
| 配准误差会传到多远？ | [房间与试验台](https://romantrnt.github.io/object-tracking/?lang=zh#registration) | [82–84](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=82) | [room_trials.csv](docs/room_trials.csv) |
| 相机能否读出两个运动标记？ | [曝光与尺度](https://romantrnt.github.io/object-tracking/?lang=zh#symbols) | [85–88](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=85) | [room_trials.csv](docs/room_trials.csv) |
| 失去视线两秒后还能知道什么？ | [偏置与方向](https://romantrnt.github.io/object-tracking/?lang=zh#stationary-noise) | [89–90](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=89) | [room_trials.csv](docs/room_trials.csv) |
| 回波属于哪台设备？ | [身份与迁移](https://romantrnt.github.io/object-tracking/?lang=zh#echoes) | [91–92](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf#page=91) | [room_trials.csv](docs/room_trials.csv) |

[引用](CITATION.cff) · [实测方案](docs/fieldwork.md) · [方法、数据与许可](docs/bounds.zh-CN.md)

## 3.99 秒时哪条笔画继续？

相机重新看到 OT-42。模拟中，内部估计的尖端误差为 22.65 毫米，接收端收到的是不含坐标的 `unavailable`。4.00 秒时，新的笔画以 6.62 毫米误差开始。**OT-17 继续绘制。** 把[回放](https://romantrnt.github.io/object-tracking/?lang=zh#pair)向前推进一帧，比较两条消息。决策仅使用观测历史，只有评分时使用真值。

![两条独立时间线和重新入场](docs/figures/visits-ZH.png)

[已验证的记录格式](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/wire.py)包含稳定的 `device_id`、入场编号、序号和位姿时间。每台设备分别标记中心、姿态、尖端、轴向和墙面落点的有效性。`predicted` 可移动预览光标。只有 `current`、有效交点和按下触发键同时成立时才绘制。上一次入场的迟到包不能续接旧笔画。第 15 和 22 页给出用 OSC 传输这些状态的示例。

固定时隙后，**16 组双机与单机对照**的输出完全一致。地址正确仍可能对应错误的实物。在[交换标识的试验](https://romantrnt.github.io/object-tracking/?lang=zh#assignment)中，两路关联同时出错时，每台设备都接收了 66 条错误观测。实测还需独立身份参考、无线与相机容量测量、房间测量和显示端计时。

### 配准检验

中断后多等 20 毫秒，错误从 61,056 次输出中的 21 次降到 60,160 次中的零次，代价是少了 875 次正确输出。把全部控制点坐标平移 30 毫米后，**同样的 60,160 次中有 60,154 次**超限。在[试验台](https://romantrnt.github.io/object-tracking/?lang=zh#fixture)中，可对 120 份实测文件重新配准，并用其余 16 个点检验。试验台考察局部几何，双设备试验使用模拟数据。

![配准检验](docs/figures/registration-ZH.png)

从[设备身份](https://romantrnt.github.io/object-tracking/research/?lang=zh#map/Device%20identity/1)可查阅[测试日志](https://romantrnt.github.io/object-tracking/research/?lang=zh#note/86%20Read%20the%20wire)、[接收端代码](https://romantrnt.github.io/object-tracking/research/?lang=zh#file/lab/experiments/paired/wire.py)和[来源索引](https://romantrnt.github.io/object-tracking/research/?lang=zh#note/Sources)。[方法说明](docs/bounds.zh-CN.md#visits)给出用 48 个输入文件核对已发表表格的步骤。[笔记本](https://romantrnt.github.io/object-tracking/research/?lang=zh#books)可查看保存的代码和结果。若要重跑 Python、回放 Rerun 记录或打开 MuJoCo 场景，请下载 [research 分支](https://github.com/romantrnt/object-tracking/tree/research)并打开 [Start Here](https://romantrnt.github.io/object-tracking/research/?lang=zh#note/Start%20Here)。

## 两次测距之间发生了什么？

先加速，再匀速，最后制动。中间一秒的水平加速度为零，尖端仍移动一米。IMU 测量比力和角速度。要恢复位移，还需知道先前的速度、姿态和重力。

![加速度、速度与位置](docs/figures/integral-ZH.png)

四路试验中，IMU 每 10 毫秒推进一次状态。1.50 秒时两条光路同时中断。1.55 秒时收到 1.50 秒测得的九个距离。滤波器先修正测量时刻的状态，再重放五步。逐帧移动时间轴，可看到迟到的数据如何改变当前估计。

![采样时刻与接收时刻](docs/figures/capture-ZH.png)

在同一条模拟轨迹的 **32 组配对噪声**中，正常测距使 28 组的尖端峰值误差下降。只有 **1 组**在两秒遮挡的所有采样时刻均满足 20 毫米要求。峰值中位数从仅用 IMU 的 53.11 毫米降至 31.00 毫米。若同样的数据全部按接收时间处理，则升至 174.78 毫米。

墙面落点需单独评估。正常测距时，提前 30 毫秒预测将峰值中位数从 193.60 降至 40.01 毫米。若 N1 和 N5 的距离均偏大 450 毫米，预测会把速度估计误差也向前延伸，峰值中位数反而从 182.07 增至 222.57 毫米。

![八种配对条件](docs/figures/combined-ZH.png)

[重放数据包](https://romantrnt.github.io/object-tracking/?lang=zh#chain) · [方法与局限](docs/chain.md) · [Python](docs/chain.py) · [CSV](docs/chain.csv)

## 每次只用四条射线，九台相机有什么用？

[比较视角](https://romantrnt.github.io/object-tracking/?lang=zh#rays) · [移动顶部相机](https://romantrnt.github.io/object-tracking/?lang=zh#ceiling) · [查看房间截面](https://romantrnt.github.io/object-tracking/?lang=zh#survey)

八个角和一个俯视位置构成参考布局。为便于说明，图中把相邻传感器归入同一节点。实际安装时可以分别标定相机光心和天线相位中心。最优节点数仍有待研究。

在无遮挡的房间里，对 192 个位置重复 32 组噪声试验。两种方法共享同一粗略位置，每次只用四条射线。固定使用顶部四台相机时，所有点的误差第 95 百分位为 **12.06 毫米**。在当前测量前从九台相机中选取四台，该值降至 **7.97 毫米**。使用全部九条射线时为 6.47 毫米。

![32 组配对试验中的位置误差](docs/figures/four-rays-ZH.png)

把全部相机的[标定坐标](https://romantrnt.github.io/object-tracking/?lang=zh#calibration)平移 30 毫米。射线间的残差保持不变，但 6144 个位置估计全部超出 20 毫米。这说明需要独立的参考坐标。

![单台相机与整个坐标系的偏移](docs/figures/bias-ZH.png)

## 无线电何时有帮助？

[切换四路输入](https://romantrnt.github.io/object-tracking/?lang=zh#compare) · [改变遮挡起点](https://romantrnt.github.io/object-tracking/?lang=zh#phases) · [逐帧查看恢复](https://romantrnt.github.io/object-tracking/?lang=zh#restart)

在固定增益模型中，短时遮挡可能在无线电修正到达前就结束。沿同一轨迹选取 33 个起点。遮挡 250 毫秒时，无线电仅在 2 个起点降低尖端误差峰值。遮挡 2 秒时，全部 33 个起点均有改善。暂停输出的时间仍由光学数据的时龄决定。

![五种遮挡时长与 33 个起点](docs/figures/phase-study-ZH.png)

[另一项惯性滤波试验](https://romantrnt.github.io/object-tracking/?lang=zh#eskf)直接使用各基站的测距值。光学信号中断两秒时，无偏测距使误差峰值的中位数从 **59.27 降至 35.16 毫米**。32 次试验中仅有一次全程满足 20 毫米要求。两个基站的测距持续偏大 450 毫米时，中位数升至 314.02 毫米。在相同数据上使用三倍标准差门限后，该值降至 39.48 毫米。

![六种测距处理方式的尖端误差](docs/figures/range-test-ZH.png)

[测距偏差](https://romantrnt.github.io/object-tracking/?lang=zh#nlos) · [协方差检验](https://romantrnt.github.io/object-tracking/?lang=zh#consistency) · [时钟偏差](https://romantrnt.github.io/object-tracking/?lang=zh#skew) · [方法与数据](docs/comparison.md)

## 相同记录，两种运动

无线电标签沿直线运动，物体可绕它向两个方向转动。分别选取合理的初速度和符号相反的陀螺仪偏置。九条测距和六路 IMU 读数全部相同。应该在墙上哪一处落笔？

![同一标签轨迹、相反转向和逐渐分离的墙面交点](docs/figures/opposite-ZH.png)

*标签偏移 80 毫米，分别以 0.5°/秒向相反方向旋转，两秒后尖端相距 9.08 毫米，墙面交点相距 174.55 毫米。左图放大横向尺度。[改变运动](https://romantrnt.github.io/object-tracking/?lang=zh#twins) · [核对假设](docs/bounds.zh-CN.md#twins)。*

[八个图像点](https://romantrnt.github.io/object-tracking/?lang=zh#centroids)展示第二个视角如何提高深度精度。相机位置共同偏移 30 毫米时，N3 + N4 的所有图像检验仍通过，但 601 帧的尖端全部超差。应保留独立的房间控制点。

## 遮挡解除后位置是否恢复？

静止期间的低抖动很难预测下一次恢复的位置。假设设备在遮挡前后保持静止。即使允许试验后再选择球心，要覆盖所有恢复位置，球的半径至少多大？

![两组公开记录中覆盖指定数量恢复点所需的最小半径](docs/figures/stationary-ZH.png)

*实测数据。[K. Rijnieks](https://doi.org/10.5281/zenodo.23338806) 记录了十个单次读数。[Niehorster、Li 和 Lappe](https://doi.org/10.5281/zenodo.569884) 记录了 20 组，每组 180 帧。本分析对每组取均值，再按设备分别中心化。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [数据与推导](docs/bounds.zh-CN.md#returns)。*

[将半径设为 20 毫米](https://romantrnt.github.io/object-tracking/?lang=zh#returns)。十个单次读数最多容纳三个。另一组二十个均值中可容纳十六个。两项试验的设备和步骤不同，且均等待数秒后才采样。[接口返回的有效位姿](https://romantrnt.github.io/object-tracking/?lang=zh#runtime)也可能缺少末次光学采样时间。[查看连续报告共享误差的影响](https://romantrnt.github.io/object-tracking/?lang=zh#dependence)。

## 两秒内的五十次校正

在 64 组配对模拟中，保持 IMU 记录和全部 50 个位姿误差不变。两路光学观测同时中断一秒时，37 条轨迹每个采样时刻均满足 20 毫米要求。若将一路观测移入该空档，64 条全部达标。单路连续 25 赫兹也全部达标。

![相同噪声下两种时序的尖端误差中位数及观测时刻](docs/figures/schedules-ZH.png)

*短线表示采样时刻。[移动观测时刻](https://romantrnt.github.io/object-tracking/?lang=zh#budgets) · [计算缺失时间](https://romantrnt.github.io/object-tracking/?lang=zh#availability) · [复现](docs/bounds.zh-CN.md#budgets)。*

在共同中断时设置 80 毫秒时限，所有已输出点都符合要求，代价是每次缺失 930 毫秒。无线电也有自己的失效方式。[移动先验](https://romantrnt.github.io/object-tracking/?lang=zh#masking)直至四条正确测距被拒，或在错误位置[闭合距离差环路](https://romantrnt.github.io/object-tracking/?lang=zh#closure)。

## 一个可穿戴模块能带来什么？

主要方案由房间跟踪手持物体。一个可穿戴模块可以提供相对位置和方向。要把它们映射到墙面，还需知道模块相对房间或墙面的位姿。本方案无需头显。

![房间观测、局部测量和两者组合](docs/figures/reference-ZH.png)

*在持续两秒的光学中断模拟中仍有无线电测距。通过可见模块修正姿态，使方向误差峰值中位数从 0.200° 降至 0.173°。64 次中仍有 58 次尖端超出 20 毫米。经模块获得完整位姿时，尖端误差峰值中位数为 7.78 毫米。仍有直接视线时为 5.59 毫米。[移动参考系](https://romantrnt.github.io/object-tracking/?lang=zh#relative) · [比较输入](https://romantrnt.github.io/object-tracking/?lang=zh#bridge) · [同时遮挡](https://romantrnt.github.io/object-tracking/?lang=zh#coast) · [条件与来源](docs/bounds.zh-CN.md#relative)。*

## 把笔画反过来会怎样？

倒置公开 UWB 记录的 1664 个位置。到参考路径最近点的距离 **P90 仍为 14.63 毫米**。改为在相同经过时间比较，P90 就从 16.35 升至 340.15 毫米。空间上最近的点在时间上可能相距几秒。

![20.102 秒时同一 UWB 路径的正序与倒序](docs/figures/order-ZH.png)

*改编自 [Cao 与 Dhekne 的示例 2](https://doi.org/10.5281/zenodo.11496545)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。两图均保留原始配准。[调整时钟](https://romantrnt.github.io/object-tracking/?lang=zh#order) · [隐藏数据包](https://romantrnt.github.io/object-tracking/?lang=zh#winding) · [方法](docs/bounds.zh-CN.md#order)。*

## 何时可以恢复输出？

在[带延迟的模拟重放](https://romantrnt.github.io/object-tracking/?lang=zh#reentry)中，两条距离偏大 450 毫米。在绘制之前检查尖端估计均方根误差和光学时龄。理想遮挡信号会删除 224 个正确输出，却让 **88 个错误全部通过**。它们均发生在恢复之后。先检验测距在该情景下能消除这 88 个错误且不减少输出量。较慢轨迹即使连续五次合格也会再次出错。[查看 32 次模拟](docs/bounds.zh-CN.md#reentry)。

![解除遮挡前 50 毫秒到之后 400 毫秒的输出超限](docs/figures/after-ZH.png)

## Wi-Fi 能感知什么？

[更换天线](https://romantrnt.github.io/object-tracking/?lang=zh#channel)后，空办公室也可能触发警报。在[另一组记录](https://romantrnt.github.io/object-tracking/?lang=zh#schedule)中，仅凭经过时间便能判对 826 个计分秒中的全部。重复的活动安排已足够。在根据运动暂停绘制之前应先进行这些对照。

![最差的平面位置与两种误差分布](docs/figures/prism-ZH.png)

*四组同步阵列定位行人。用每组平均位置评分得到 **P95 为 775 毫米**，以末次位置给同一批估计评分则为 822 毫米。另一项强制搜索在 2605 个空房秒内每秒都给出坐标。改编自 [Euchner 等](https://doi.org/10.18419/DARUS-4973)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[比较时间](https://romantrnt.github.io/object-tracking/?lang=zh#prism) · [检验空房](https://romantrnt.github.io/object-tracking/?lang=zh#quiet) · [数据与评分](docs/bounds.zh-CN.md#prism)。*

这些记录没有配对的光学中断、手持尖端或射线参考。在同步试验验证增益前，位姿估计不使用 Wi-Fi。

## 遮挡后的前 98 毫秒

[遮挡前](https://romantrnt.github.io/object-tracking/?lang=zh&moment=before#fusion) · [跳过首个包](https://romantrnt.github.io/object-tracking/?lang=zh&moment=skip#fusion) · [首次校正](https://romantrnt.github.io/object-tracking/?lang=zh&moment=radio#fusion) · [长时间遮挡](https://romantrnt.github.io/object-tracking/?lang=zh&moment=late#fusion) · [光学恢复](https://romantrnt.github.io/object-tracking/?lang=zh&moment=back#fusion)

![四路数据的到达时间](docs/figures/packets-ZH.png)

标记代表数据送达时刻。阴影从 4.000 秒开始，此时两条光路均中断。最后一帧相机数据采于 3.992 秒。Lighthouse 的数据虽然在 4.002 秒才到达，却对应更早的 3.990 秒。

| 模型输入 | 频率 | 周期 | 延迟 | 作用 |
|---|---:|---:|---:|---|
| IMU | 500 Hz | 2 ms | 0 ms | 推算运动与旋转 |
| LED → 红外相机 | 125 Hz | 8 ms | 8 ms | 校正位置、速度与旋转 |
| Lighthouse → Tundra | 100 Hz | 10 ms | 12 ms | 校正位置、速度与旋转 |
| UWB | 20 Hz | 50 ms | 48 ms | 按轴校正三维位置 |

**4.048 秒。** 收到 4.000 秒的 UWB 数据。采样时光学数据时龄只有 8 毫秒，尚未达到 24 毫秒的门限，因此跳过校正。

**4.098 秒。** 收到 4.050 秒的测量，此时对应的光学数据时龄为 58 毫秒。将先前位置调整 (−5.8, −1.4, +4.2) 毫米，再重放 24 个 IMU 步长。当前光学数据已过去 106 毫秒，输出仍暂停。

![有无无线电校正的尖端误差](docs/figures/radio-effect-ZH.png)

首次校正使误差增加 0.4 毫米。到 5.748 秒时，累计校正使误差减少约 211 毫米。6.008 秒时收到恢复后的第一帧相机数据。

在同一帧分别改变 **5 至 100 Hz 的更新频率**和 **0 至 200 毫秒的传输延迟**。停在无线数据包上改变延迟时，光标跟随同一次测量。重置可恢复无遮挡的轨迹。自动模式在光路同时中断时显示与锚点的紫色示意连线。切换显示图层不影响估计。

[239 条无线数据包记录](docs/radio.csv) · [12 组实验](docs/rates.json) · [数据格式](docs/timing.md) · [Rust 实现](src/lib.rs)

## 从物体结构到房间几何

[剖面](https://romantrnt.github.io/object-tracking/?lang=zh#body) · [移动握持位置](https://romantrnt.github.io/object-tracking/?lang=zh#grip) · [比较高度](https://romantrnt.github.io/object-tracking/?lang=zh#layouts) · [数据](docs/layouts.json)

![刚性内芯、光学窗口与工作尖端](docs/figures/body-ZH.png)

把尖端抵在凹槽内并转动外壳时，估计出的 P 应保持不动。若出现圆弧，可能是偏移量标定有误，也可能是外壳变形使标记移动。改变握力重复实验有助于区分两种原因。

![四个与八个发光点的表面展开图](docs/figures/grip-ZH.png)

遮挡带沿整个圆周覆盖全长的 2% 至 38% 区间。四个发光点中有两个露出，八个中有四个露出。两个三维点不能确定绕连线的旋转。露出的发光点也未必能被每台相机看见。

![高度 1.5 米处的基站可见性](docs/figures/stations-ZH.png)

在 1.5 米高度，1600 个采样点中有 24 个落在屏风内。在剩余的 1576 个点中，对角两台基站有 **545 个点**具备两条畅通光路，四台基站则在 **全部 1576 个点**都有至少两条。在 2.5 米高度，两种配置都能越过屏风。此处比较几何冗余，量程、接收角和精度需单独验证。

## 两条红外光路

![基站发射与物体发射的区别](docs/figures/optics-ZH.png)

绿色实线从 Valve 基站指向物体上 Tundra 的光敏元件。蓝色虚线从物体上的非对称 LED 阵列指向房间内的红外相机。两个系统各自标定。Quest 把相机装在头显上，本方案把相机固定在房间里。这里采用公开的光学原理，未对 Quest 或 Valve 固件进行逆向工程。

| 节点 | 高度 | 建议配置 |
|---|---:|---|
| N1–N4 | 2.75 米 | 红外相机与 UWB 锚点。比较 N1、N3 对角两台 Lighthouse 2.0 基站与 N1–N4 四台基站 |
| N5–N8 | 0.65 米 | 红外相机、UWB 锚点和可选的 RGB-D 相机。低位节点需要防撞保护 |
| N9 | 2.90 米 | 房间中央上方的红外相机、UWB 锚点、主动标记同步器和可选的俯视深度相机（如 Orbbec Femto Mega） |

仿真假设天花板高 3 米。物体上固定一台 Tundra、红外标记、IMU 和 UWB 标签。四台跟踪器可用于两种独立实验。固定在同一刚体上可比较标定后的位姿一致性，分装在四个物体上可研究多目标跟踪。同一遮挡物可能挡住多个跟踪器。激光雷达用于测量静态墙面。点击[房间中的节点](https://romantrnt.github.io/object-tracking/?lang=zh#room)检查坐标和设备。在[红外实验](https://romantrnt.github.io/object-tracking/?lang=zh#infrared)中依次遮挡接收器和 LED。方向切换只影响示意图。

## 两秒遮挡的影响

| 第 4 至第 6 秒停用的输入 | 尖端峰值 | 平面峰值 |
|---|---:|---:|
| [无](https://romantrnt.github.io/object-tracking/?lang=zh&case=baseline) | 5.2 mm | 11.2 mm |
| [红外相机](https://romantrnt.github.io/object-tracking/?lang=zh&case=cameras) | 10.1 mm | 21.9 mm |
| [Lighthouse](https://romantrnt.github.io/object-tracking/?lang=zh&case=lighthouse) | 5.7 mm | 12.7 mm |
| [两条光路](https://romantrnt.github.io/object-tracking/?lang=zh&case=blackout) | 330.9 mm | 658.0 mm |
| [光学及 UWB](https://romantrnt.github.io/object-tracking/?lang=zh&case=inertial) | 605.9 mm | 1001.2 mm |
| [全部四路](https://romantrnt.github.io/object-tracking/?lang=zh&case=hold) | 1231.5 mm | 6008.1 mm |

![光路恢复前后的误差，每两毫秒采样一次](docs/figures/recovery-ZH.png)

停止输出时内部估计仍在继续。第 5.996 秒出现的 658 毫米峰值并未显示。第 6.008 秒恢复输出，尖端误差仍达 97 毫米，墙上的首点偏移了 192.9 毫米。再过 8 毫秒，尖端恢复到容差范围，墙面误差仍有 26.3 毫米。

在[遮挡时长对比](https://romantrnt.github.io/object-tracking/?lang=zh#results)中选择 100 毫秒。尖端误差最多为 9.4 毫米，但输出中断了 38 毫秒。改为 250 毫秒，尖端误差峰值升至 25.2 毫米。需要分别验证精度和连续性。UWB 输入是合成的位置观测，未模拟人体或织物内的无线电传播。

## 从位姿到墙面

参考点位置 **C** 和旋转 **R** 决定尖端 **P = C + Rr**，其中 **r** 为标定得到的偏移。尝试[绕纵轴旋转](https://romantrnt.github.io/object-tracking/?lang=zh#geometry)，侧面标记会移动，但射线方向保持不变。垂直瞄准 2 米外的墙面时，1° 的角度误差可产生约 35 毫米的偏差。

将[迟到的测量](https://romantrnt.github.io/object-tracking/?lang=zh#timing)应用到采样时刻的状态，再按时间顺序重放 IMU 记录。显示时刻预测与笔迹平滑是两个独立的步骤。中断后应另起一笔。第 15 和 22 页给出了传入 TouchDesigner 的 OSC 消息建议。此仓库不包含实际设备驱动程序。

## 复现实验

下载仓库并在本地打开 [dist/index.html](dist/index.html)。按空格暂停，点击事件时间定位到对应帧，复制场景链接或导出包含 6001 个采样点的 CSV。[事件文件](docs/events.json)内每个索引步长为 2 毫秒，−1 表示事件未发生。

将 `index.html` 与 [lab.html](dist/lab.html) 放在同一目录即可离线使用嵌入式实验。也可单独打开后者，查看两台设备的消息并重新计算配准。使用 `python3 docs/room_trials.py` 核对原始数据。[在线研究目录](catalog/README.md)根据公开知识库的固定版本单独构建。

重新构建需要 Rust、Node.js 和 Python 3。[测量方案](docs/fieldwork.md)列出了独立参考系统、角落测试和时钟误差检查。[英文详解](README.md)提供装置示意图和论文分析，另见[参考资料](sources.json)。

```sh
rustup target add wasm32-unknown-unknown
python3 -m pip install -r docs/requirements.txt
sh docs/reproduce.sh
```
