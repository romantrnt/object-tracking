[English](README.md) | [Русский](README.ru.md) | [**简体中文**](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=zh)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](dist/)

在 10 × 10 米的房间里，当人或织物挡住视线时，能否持续跟踪刚体的工作端并确定它指向墙面上的哪一点？本研究要求**每个采样时刻的尖端三维误差均不超过 20 毫米**。

[打开实验](https://romantrnt.github.io/object-tracking/?lang=zh) · [查看恢复首帧](https://romantrnt.github.io/object-tracking/?lang=zh&case=blackout&focus=return) · [中文技术报告，共 33 页](dist/Object-Tracking-ZH.pdf) · [事件数据](docs/events.json)

![九个节点的空间分布](docs/figures/room-ZH.png)

以下结果来自已知轨迹的数值仿真。两条光路同时中断两秒时，模型未达到精度要求。实际设备仍需独立验证。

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

## 两条红外光路

![基站发射与物体发射的区别](docs/figures/optics-ZH.png)

绿色实线从 Valve 基站指向物体上 Tundra 的光敏元件。蓝色虚线从物体上的非对称 LED 阵列指向房间内的红外相机。两个系统各自标定。Quest 把相机装在头显上，本方案把相机固定在房间里。这里采用公开的光学原理，未对 Quest 或 Valve 固件进行逆向工程。

| 节点 | 高度 | 建议配置 |
|---|---:|---|
| N1–N4 | 2.75 米 | 红外相机、UWB 锚点、Lighthouse。先在 N1 和 N3 测试现有两台基站，扩展到四台前确认 2.0 兼容性 |
| N5–N8 | 0.65 米 | 红外相机、UWB 锚点，预留 RGB-D 安装位，需防撞 |
| N9 | 2.90 米 | 房间中央上方，配置红外相机、UWB、标记同步，预留 Orbbec Femto Mega 安装位 |

仿真假设天花板高 3 米。物体上固定一台 Tundra、红外标记、IMU 和 UWB 标签，其余三台跟踪器可用于对照实验。激光雷达用于测量静态墙面。点击[房间中的节点](https://romantrnt.github.io/object-tracking/?lang=zh#room)检查坐标和设备。在[红外实验](https://romantrnt.github.io/object-tracking/?lang=zh#infrared)中依次遮挡接收器和 LED。方向切换只影响示意图。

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

传感器位置 **t** 和旋转 **R** 决定尖端 **p = t + Rr**，其中 **r** 为标定得到的偏移。尝试[绕纵轴旋转](https://romantrnt.github.io/object-tracking/?lang=zh#geometry)，侧面标记会移动，但射线方向保持不变。垂直瞄准 2 米外的墙面时，1° 的角度误差可产生约 35 毫米的偏差。

将[迟到的测量](https://romantrnt.github.io/object-tracking/?lang=zh#timing)应用到采样时刻的状态，再按时间顺序重放 IMU 记录。显示时刻预测与笔迹平滑是两个独立的步骤。中断后应另起一笔。第 22 页给出了传入 TouchDesigner 的 OSC 消息建议。此仓库不包含实际设备驱动程序。

## 复现实验

下载仓库并在本地打开 [dist/index.html](dist/index.html)。按空格暂停，点击事件时间定位到对应帧，复制场景链接或导出包含 6001 个采样点的 CSV。[事件文件](docs/events.json)内每个索引步长为 2 毫秒，−1 表示事件未发生。

重新构建需要 Rust、Node.js 和 Python 3。[测量方案](docs/fieldwork.md)列出了独立参考系统、角落测试和时钟误差检查。[英文详解](README.md)提供硬件照片和论文图示，另见[参考资料](sources.json)。

```sh
rustup target add wasm32-unknown-unknown
python3 -m pip install -r docs/requirements.txt
sh docs/reproduce.sh
```
