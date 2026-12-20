[English](README.md) | [Русский](README.ru.md) | [**简体中文**](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=zh)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-ZH.pdf)

在 10 × 10 米的房间里，当人或织物挡住视线时，能否持续跟踪刚体的工作端并确定它指向墙面上的哪一点？本研究要求**每个采样时刻的尖端三维误差均不超过 20 毫米**。

[打开实验](https://romantrnt.github.io/object-tracking/?lang=zh) · [查看恢复首帧](https://romantrnt.github.io/object-tracking/?lang=zh&case=blackout&focus=return) · [中文技术报告，共 56 页](dist/Object-Tracking-ZH.pdf) · [事件数据](docs/events.json)

![九个节点的空间分布](docs/figures/room-ZH.png)

以下结果来自已知轨迹的数值仿真。两条光路同时中断两秒时，模型未达到精度要求。实际设备仍需独立验证。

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

[引用](CITATION.cff) · [实测方案](docs/fieldwork.md)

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

将[迟到的测量](https://romantrnt.github.io/object-tracking/?lang=zh#timing)应用到采样时刻的状态，再按时间顺序重放 IMU 记录。显示时刻预测与笔迹平滑是两个独立的步骤。中断后应另起一笔。第 22 页给出了传入 TouchDesigner 的 OSC 消息建议。此仓库不包含实际设备驱动程序。

## 复现实验

下载仓库并在本地打开 [dist/index.html](dist/index.html)。按空格暂停，点击事件时间定位到对应帧，复制场景链接或导出包含 6001 个采样点的 CSV。[事件文件](docs/events.json)内每个索引步长为 2 毫秒，−1 表示事件未发生。

重新构建需要 Rust、Node.js 和 Python 3。[测量方案](docs/fieldwork.md)列出了独立参考系统、角落测试和时钟误差检查。[英文详解](README.md)提供硬件照片和论文图示，另见[参考资料](sources.json)。

```sh
rustup target add wasm32-unknown-unknown
python3 -m pip install -r docs/requirements.txt
sh docs/reproduce.sh
```
