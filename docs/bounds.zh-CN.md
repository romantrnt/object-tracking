[English](bounds.md) · [Русский](bounds.ru.md) · [简体中文](bounds.zh-CN.md)

# 哪些观测值得信任

物体在 10 × 10 × 3 米的房间内运动。估计房间坐标系中的物体原点、完整姿态、沿物体 +Y 轴偏移 180 毫米的实体尖端以及指向 Y = 10 米墙面的射线。**尖端在每个请求时刻均须满足 20 毫米的误差上限。新增试验单独检验物体原点在房间中绝对位置误差的 20 毫米上限。** 缺失输出不能算作全程通过。95% 的时间占比、超过 100 毫米的偏差和墙面 50 毫米阈值只用于补充分析。较小的均方根误差和 P95 都不能证明满足最大误差要求。

**两路独立输出。** 每台设备分配固定地址。单机对照时保留另一台的空时隙。交叉时同时核对每次观测的归属与输出标识。按设备分别统计在场请求、输出、错误及未输出次数。即使数值准确，发给错误设备也算失败。双机模拟使用独立的时序。首页模拟器的四个频率仅用于单条轨迹。

**复现。** 按[构建说明](../README.zh-CN.md)在项目根目录运行 `sh docs/reproduce.sh`。单项计算使用[指定版本的 Python 软件包](requirements.txt)。第 60、70–71、73–76、78、83–84、88–89 和 92 页使用公开实测记录。第 80 和 87 页在模拟队列中另用本地处理时间。标准构建读取注明来源的紧凑表格。下方可选命令可从公开存档重新生成输入。评分无需连接设备或访问网络。

```sh
python docs/boundaries.py
python docs/sight.py
python docs/returns.py
python docs/budgets.py
python docs/bridge.py
python docs/order.py
python docs/reentry.py
python docs/radio_checks.py
```

<a id="twins"></a>

## [57 · 观测完全相同的两条轨迹](https://romantrnt.github.io/object-tracking/?lang=zh#twins)

令无线电标签位置为 `s(t) = (4.5 + 0.5t, 5, 1.5)` 米，在物体坐标系中的偏移为 `r = (0, −0.08, 0)` 米。绕竖直轴旋转 ±ωt，令 `p = s − Rr`，分别设置与角速度相反的恒定陀螺仪偏置。标签位置相同。两只陀螺仪都读零。由于 r 水平，两个加速度计都测得 `Rᵀ(p″ − g) = ω²r − g`。两个 IMU 原点的初速度相差 2ω‖r‖。令 r 为零即可消除此差异。

当 ω = 0.5°/秒且 t = 2 秒时，两处墙面交点相距 `10 tan(1°)` 米。由三角不等式，任何单一答案在至少一种情形下都将偏离 87.27 毫米以上。此反例假设偏置未知且区间内没有光学方向观测。其他运动激励可能消除歧义。[公式和检验](boundaries.py) · [126 个样本](opposite.csv) · [Solà 的姿态约定](https://arxiv.org/abs/1711.02508)。

<a id="incidence"></a>

## [58 · 从尖端到有限墙面](https://romantrnt.github.io/object-tracking/?lang=zh#incidence)

法向距离 d 从旋转中心量起。尖端与光束同轴。偏航误差 δ 引起的尖端位移大小为 `360 sin(δ/2)` 毫米。墙面准确时，交点沿 X 轴移动 `d [tan(θ + δ) − tan θ]`。可将精确结果与 θ 处的局部导数比较。两条射线各自与对应平面相交。测绘误差会沿 Y 轴移动墙面中心，或使墙面绕中心竖线旋转。

当 `abs(n·u) < 10⁻⁸`、射线参数为负或交点超出 10 × 3 米的矩形时，停止输出。这只是数值检查。输出前还需传播位姿和墙面测绘的不确定度。深度相机或激光雷达可以提供静态几何，本模型没有穿透织物的位姿观测。[算例](incidence.csv) · [RoomAlive](https://www.microsoft.com/en-us/research/project/roomalive/)。

**轴向旋转。** 将物体轴线对准墙面法线。尖端沿轴向偏移 180 毫米，横向偏移 e 毫米。光束向该侧倾斜 β。若距离 d 以米计，交点圆轨迹的带符号半径为 `r = e + (1000d − 180) tan β` 毫米。滚转角为 φ 时弦长为 `2 abs(r sin(φ/2))`。取 e = 0、β = 0.30°、d = 5 米时，旋转半圈会让交点移动 50.48 毫米，而尖端固定。直径比较两种滚转状态。若允许选圆心作为估计，最坏偏差为 abs(r)。[730 项精确检验](axial.csv)。

[Salemi Parizi、Whitmire 和 Patel 的 AuraRing](https://doi.org/10.1145/3369831) 用单一磁轴测量相对手腕的位置及方向。滚转角不可观测。第 3 和第 7 节及表 1 说明几何与 8.1–15.6 厘米间距下的试验条件。图 19 的书写比较使用手腕的光学位置。本研究未将其精度或量程用于第 68 页的模块。自由运动的物体还需确认方向正负。

<a id="centroids"></a>

## [59 · 八个图像点能提供什么](https://romantrnt.github.io/object-tracking/?lang=zh#centroids)

质量 0.50 千克的滑台和扭转弹簧按阶跃响应解析解运动 6 秒。对 601 个位姿逐一用 Brown–Conrady 模型将编号已知的发光点投影到 1920 × 1200 的图像上。检查发射角和图像边界。各轴像素噪声标准差为 0.18 像素。同一视角的重复采样相互独立且同时发生。通常使用八个二维点。加入握持遮挡后，N3 + N4 可见五点，四台相机可见八点。

每帧从相同的初始位姿[拟合](sight.py)平移和右乘旋转增量。用数值差分检验投影雅可比矩阵。按点计算均方根误差。示例筛选要求该误差低于 0.55 像素，同时尖端不确定椭球的三倍标准差长半轴不超过 20 毫米。局部法矩阵的逆没有计入外参误差。将所有标定相机中心沿 X 轴平移 +30 毫米后，N3 + N4 的所有帧都通过两项筛选，却全部超出尖端误差限值。共同平移在投影方程中抵消。[24 组比较](sight.csv)。

[相机模型](camera-model.json)保存种子 440719 在 26 幅标定图像和独立三维测量之后的生成器状态。保留索引能被 4 整除的可见点作检验。重复曝光使用种子 706352。可用 OpenCV 5.1 运行 `python docs/camera_setup.py` 核对拟合，只有 `--write` 会更新模型。[标定代码](camera_setup.py)。

<a id="returns"></a>

## [60 · 静止设备恢复后的离散程度](https://romantrnt.github.io/object-tracking/?lang=zh#returns)

**公开实测数据再分析。** 每台设备保留自己的坐标系。假设每组记录对应同一未知固定点。对每个 k 求至少覆盖 k 个位置的最小球。枚举由一至四个仿射无关点在其仿射包中确定的球心。取各球心到第 k 个最近点的距离，再取最小值。全组的下界为最远点对距离的一半。两组数据中，该点对的中点都能达到下界。

**K. Rijnieks (2026)**，[Lighthouse Stylus, Tracking Characterization Dataset v2.1.0](https://doi.org/10.5281/zenodo.23338806)。从[公开版本](https://gitlab.com/kriwkrow/lighthouse-stylus-dataset/-/tree/162d9f7506554e409e2cabe0b2321be80f4fa084)读取 `occlusion_recovery_2026-07-20.csv`。移除遮挡约四秒后各取一个位置，共十次。第 1 与第 8 次相距 195.22 毫米。半径 20 毫米的球最多容纳 3/10。

**D. C. Niehorster、L. Li 和 M. Lappe (2017)**，[ViveTestCodeData v1.0.0](https://doi.org/10.5281/zenodo.569884)，[图 8](https://doi.org/10.1177/2041669517708205)，`cover_uncover_HMD3.mat`。恢复五秒后，每次用 180 帧求均值。20 个均值中有 16 个能落在半径 20 毫米的球内。覆盖所有点需要 54.66 毫米。这些界限来自不同试验方案，不能确定首次安全恢复时间、房间绝对精度或产品排名。

两组原始记录、[派生数据](returns.csv)和[计算界限](returns.json)均采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。按上述方法处理后，将米转换为毫米，并分别按各组均值平移。[导入和计算脚本](returns.py)核验压缩包内文件的哈希值。安装 `h5py` 后运行 `python docs/returns.py --from-archives STYLUS.tar.gz VIVE.zip` 可从两个压缩包重新计算。

<a id="runtime"></a>

## [61 · 位姿查询针对哪个时刻](https://romantrnt.github.io/object-tracking/?lang=zh#runtime)

分开记录物理采样、数据包到达、滤波决策、渲染器请求的目标时刻和首次发光。测量时钟偏移及频率差，转换到同一时间轴。保留时间不确定度、序号、参考空间及原点重置事件。请求未来位姿需要预测。预测时长为零也不能保证光学观测是新的。

[OpenXR](https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/spaces.adoc#L657-L862) 对位置和姿态分别区分有效性和主动跟踪状态。丢弃无效分量。上次位置可能仍有效，惯性传感器也可能继续跟踪姿态。[OpenVR 位姿](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L357-L369)提供总体状态，绝对位姿查询带有[预测时长参数](https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L2514-L2531)。这些字段不能说明最近光学观测的时间、协方差或是否共用了 IMU 数据。

[306 次判定](pose-policy.csv)比较六种输入。数据包在 100 毫秒到达。到 110 毫秒时，已核验的 95 毫秒样本满足示例时限 30 毫秒，79 毫秒样本则超时。来源不透明的位姿可供预览。独立更新需要唯一、已标定并完成时间对齐的观测，还需核验不确定度与相关性。参考系跳变时应结束笔画。设备失去视线后的实际行为仍需记录验证。

<a id="dependence"></a>

## [62 · 多份报告共享误差会怎样](https://romantrnt.github.io/object-tracking/?lang=zh#dependence)

以种子 206173 生成 8192 次独立静态试验。各轴标准差为 8 毫米。方差中占比 f 的部分来自一个公共正态变量。其余部分在先验中独立，后续报告中服从系数为 ρ 的一阶平稳过程。记相关矩阵为 C。若权重 w 之和为一，则各轴精确方差为 `64 wᵀCw` 平方毫米。已知相关性时权重正比于 `C⁻¹1`。完全相同的副本按单个观测处理。

当 f = 0.6、ρ = 0.9 且有 60 份报告时，等权均值的标准差为 6.71 毫米。将名义 95% 区域的经验覆盖率与三自由度非中心卡方分布函数核对。等权协方差交集在这里保留原先的 8 毫米标准差，在给定协方差假设下处理未知相关性。报告中存在 30 毫米偏移会违反零均值假设。[数据](dependence.csv) · [Cros 等，式 4](https://arxiv.org/abs/2403.03543)。

<a id="masking"></a>

## [63 · 异常值判定取决于先验](https://romantrnt.github.io/object-tracking/?lang=zh#masking)

固定测距观测。物体位于 (5, 5, 1.5) 米，标签在原点后方 80 毫米。用向东平移 420 毫米后的精确距离替换西侧四条测距值，另外五条保持准确。按 N1 至 N9 的顺序依次更新，`H = [uᵀ, 0, −uᵀR[r]×, 0, 0]`，其中 u 从锚点指向标签。若残差绝对值不超过新息标准差的 k 倍则接受，新息方差为 `S = HPHᵀ + σ²`。测距与初始位置的标准差分别为 60 和 8 毫米。

当 k = 3 时，偏移且过度自信的先验会接受四条有偏测量，拒绝四条正确测量，最终仍向东偏移 419.70 毫米。从真值出发则拒绝全部四条偏差。这组协调误差展示了异常值掩蔽和误拒。标量门限无法保证整组观测可靠。[183 种组合](boundaries.json) · [更新](inertial.py)。

<a id="closure"></a>

## [64 · 闭环遗漏了什么](https://romantrnt.github.io/object-tracking/?lang=zh#closure)

沿八个角点按 `d(i+1) − d(i)` 顺序取有符号距离差。设错误位置的距离为 D，向真距离 d 加上 `b = D − d − min(D − d)`。以米表示的延迟全部非负。差分消去常数，观测与错误位置完全吻合且环路和为零。沿 X 轴平移 300 毫米时，最长附加路径约 420 毫米。共核验从 −500 到 +500 毫米的 101 种平移。该几何构造假设观测同时发生。

运动试验应保留各观测的时间戳、锚点顺序和天线偏移。[Zhao 等，UTIL，式 1–4](https://arxiv.org/abs/2203.14471)及[数据集](https://learnsyslab.github.io/util-uwb-dataset/)记录了带有光学参考的飞行无线电平台。金属障碍物和飞行路径不能确定织物的传播规律。本图仅使用[构造路径](boundaries.py)。

<a id="budgets"></a>

## [65 · 等观测预算下的两路位姿](https://romantrnt.github.io/object-tracking/?lang=zh#budgets)

采用 [15 维滤波器](inertial.md)和[运动模型](chain.py)。种子 29643 生成 64 组独立的 100 赫兹扰动，种子 29644 生成两组模拟位姿误差。经过 1.5 秒共同历史后，对无无线电、无数据包延迟的 200 个时刻评分。每个位姿的各轴误差独立，标准差为 4 毫米和 0.18°。两路观测协方差的非对角块为 ρR。运动固定，评分期间估计器无法访问真值。

在 `same_loss` 中，两路 25 赫兹观测都仅在 2.50–3.49 秒内有效。在 `reassign` 中，将 B 路相同的 25 个误差向量移到 1.50–2.49 秒内。脚本核对全部 50 个误差索引。峰值中位数从 18.19 降至 5.37 毫米，而单路连续 25 赫兹为 5.53 毫米。仅改变两个同位置通道的名称不会改变估计。不同物理路径的价值在于改变联合中断或误差过程。

每次试验取 15 维终点误差。对 64 个独立终点，高斯假设下平均 NEES 的名义 95% 区间为 13.69–16.37。忽略 ρ = 0.90 时为 19.07，而单位维数 NIS 仍接近一。计入 ρ 后为 14.47。NIS 按更新维数除以 6 或 12。连续新息不当作独立试验。[逐次数据](budget-trials.csv) · [代码](budgets.py)。

<a id="availability"></a>

## [66 · 可用率和精度的分母不同](https://romantrnt.github.io/object-tracking/?lang=zh#availability)

对 12800 个请求逐个分类为未输出、已输出且误差不超过 20 毫米、已输出但超差。共同中断且不限制观测时龄时，12216 个尖端位置和 12212 个物体中心位置达标，64 次中只有 37 次尖端全程达标。若光学时限设为 80 毫秒，6848 个尖端位置达标，5952 个缺失。已输出点的达标率为 100%，有效时间占比为 53.5%。每次缺失 930 毫秒，无一次全程达标。

[表格](budgets.csv)中 `age_ms=2500` 在此窗口内相当于不限时。`withheld_ms` 按单次记录，计数对所有试验求和。P95 和最大值只统计已输出结果。峰值中位数使用完整估计轨迹，避免筛选改变估计器评分。离散采样无法约束采样间的连续轨迹。实体试验应在统一时钟下记录首次发光延迟及 P50/P95/P99、最大误差、缺失和恢复。[试验方案](fieldwork.md)。

<a id="relative"></a>

## [67 · 移动参考系能否定位墙面](https://romantrnt.github.io/object-tracking/?lang=zh#relative)

W 为房间，B 为可选的单个可穿戴模块，H 为物体。`T(W,B)` 将 B 系坐标转换至 W 系。局部传感器可同时测量位移与旋转，即 `T(B,H) = inv(T(W,B)) T(W,H)`。两个世界位姿共同施加的刚体变换会完全抵消。[检验](bridge.py)让两者沿墙面平移 150 毫米，相对观测保持不变，交点却移动 150 毫米。已知模块姿态可恢复方向。房间或表面坐标原点仍需独立配准。

[Whitmire、Salemi Parizi 和 Patel 的 Aura](https://doi.org/10.1145/3307334.3326090) 报告了手臂可及范围内相对头显的中位误差，滤波后为 5.5 毫米，姿态为 0.8°。[第 5.1 和 7.2 节](https://ubicomplab.cs.washington.edu/pdfs/aura.pdf#page=7)用参考位置选择四个回归器之一，另一个 0.5° 的计算使用参考系统推导的重力方向。[Roetenberg、Slycke 和 Veltink](https://doi.org/10.1109/TBME.2006.889184)测量了相对移动源的运动。本试验无需头显，估计时不使用真值，噪声参数也未用这两项研究拟合。

<a id="bridge"></a>

## [68 · 房间仍可跟踪模块](https://romantrnt.github.io/object-tracking/?lang=zh#bridge)

物体的两路光学观测中断 2 秒。保留 100 赫兹 IMU 和 10 赫兹的九条测距，延迟 50 毫秒，每条标准差 60 毫米。以 25 赫兹增加延迟 20 毫秒的更新。直接位姿各轴标准差为 4 毫米和 0.18°。另一方案让模块 B 的房间位姿具有同样精度，并在 0.46–0.61 米间距下增加各轴标准差为 5 毫米和 0.50° 的局部位姿。假设误差为独立高斯变量。直视路径只需一个位姿。间接路径需要两个同步位姿、安装标定、局部传感器和电源。

设模块位置和姿态为 b 和 U，局部向量和旋转为 d 和 A，则 `p = b + Ud`、`R = UA`。按模块位置、模块旋转、局部位置、局部旋转排列，右扰动雅可比矩阵的两行分块为 `[I, −U[d]×, U, 0]` 和 `[0, Aᵀ, 0, I]`。传播 `JΣJᵀ` 时保留交叉项。迟到观测按采样时刻插入，只重算到当前时刻。已对齐的 60 毫秒延迟使尖端峰值中位数为 8.29 毫米。两位姿间错时 10 毫秒则为 17.29 毫米。共同遮挡会抵消收益。

[曲线](bridge.json)绘制每个时刻的中位数。[表格](bridge.csv)汇总同一轨迹的 64 个独立噪声样本。对位置、墙面、完整旋转和光束方向分别取单次峰值，对陀螺仪偏置取终点误差，对角速度取均方根误差。仅更新姿态时，后两项中位数分别从 0.0983 降至 0.0797°/秒、从 0.5996 降至 0.5979°/秒。尖端全程达标的只有 6/64。安装偏差 0.5° 使墙面误差峰值中位数从 32.57 增至 51.98 毫米。

<a id="coast"></a>

## [69 · 两路光学定位都中断时](https://romantrnt.github.io/object-tracking/?lang=zh#coast)

保留物体测距。加入模块旋转和陀螺仪偏置后得到 21 维误差。相对旋转的一阶误差为 `δθH − AᵀδθB`。在预测、Joseph 形式更新及两个右雅可比重置中保留交叉协方差。相对姿态固定时，局部测量约束偏置之差。第二个陀螺仪测量模块自身运动，单独无法给出绝对航向。在 3.49 秒用 15 个自由度评估物体的边缘分布。

共同[运动试验](chain.md)使用种子 6319，位姿使用 192745，第二个陀螺仪使用 192747。在每组内将替代方案峰值减去房间基线峰值。用种子 192746 对 64 个配对差有放回重采样 20000 次。报告原配对差中位数，以及自助法中位数的第 2.5 和 97.5 百分位数。此区间只反映单条轨迹的模拟噪声，不包含硬件、路线或模型不确定性。

当模块先验标准差为 0.10° 和 0.05°/秒时，墙面误差变化为 −2.19 毫米 [−4.35, −0.35]。改为 0.50° 和 0.25°/秒后为 +0.63 毫米 [−0.53, +1.34]。将后者低估 50 倍会使平均 NEES 达到 69.45。有独立直视路径时优先验证该路径。在模块能保留原本缺失的观测时再测试其收益。[1280 行配对试验数据](bridge-trials.csv) · [实现](bridge.py)。

<a id="order"></a>

## [70 · 同一条路径，两种时间尺度](https://romantrnt.github.io/object-tracking/?lang=zh#order)

Yifeng Cao 与 Ashutosh Dhekne，[UTrack3D](https://doi.org/10.5281/zenodo.11496545)，2024 年，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。改编自存档示例 2。[导入与检验](order.py) · [坐标对，毫米](order.csv)。可运行 `python docs/order.py --from-archive UTrack3D-main.zip` 读取存档的 MAT 输出与接收板日志，无需执行存档代码。

按序号和三块板的时钟重建经过时间，消除 40 位计数器回绕。每个序号取相对时间的中位数。起始索引为 140 和 2262，末端分别去掉 266 和 2045 个样本。沿用原刚体配准，将标记 2 转至 (Z, −X, Y) 坐标系，以片段均值为中心，按内禀 ZYX 顺序旋转 4°、5°、−3°。形状评分保留 1664 个无线电点和 2555 个参考点。按时间查询时在较长的标记记录上插值，无外推。

对每个无线电点取到全部参考点的最小欧氏距离。任意排列都不影响该统计量。时间对照保持查询时钟向前，只倒置无线电位置。第 1560 个时隙（20.102 秒）的同时刻误差从 10.19 变为 362.87 毫米。配准使用了待评估的轨迹，不能充当独立房间标定。100 毫秒偏移用于检验时间误差，不能据此推断传输延迟。

<a id="winding"></a>

## [71 · 恢复时跨过了几个周期？](https://romantrnt.github.io/object-tracking/?lang=zh#winding)

沿用第 70 页的 [Cao 与 Dhekne 存档](https://doi.org/10.5281/zenodo.11496545)。[相位样本](phase.csv)和[缺包统计](winding.csv)沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。公开输入固定了存档的峰值选择和相对时间。重新提取峰值会改变边界结果。在 0.65 米/秒、4 毫米余量和缺失 3 包时，另一次提取得到 524 个唯一解，存档则为 525 个。第 1110 至 1114 包间第一块板的增量由 −4.072 变为 −4.097 毫米，增加一个周期的候选解跨过了 70.997 毫米的界限。

令 δ 为相位增量折回一个周期后在 3.993 GHz 下乘以 λ/(2π) 得到的毫米值。枚举满足 `abs(δ + nλ) ≤ 2000 v Δt + e` 的整数 n，其中 v 用米/秒，时间用秒，e 用毫米。两条路径在差分中符号相反，因此变化量最多可达移动距离的两倍。假设天线固定且传播路径连续。余量只是实验参数，不提供概率保证。

枚举相互重叠的窗口，要求此前连续五包完整，直到恢复都没有自然缺包。每块板都恰好有一个整数时才有唯一解。任一块板与完整序列的差异超过 λ/2 即计一次不符。一致性与唯一性都不能证明真值。隐藏 12 包时，最短弧产生 266 次不符，将测得变化加到预测历史产生 221 次，按此前斜率选取最近周期产生 97 次。[order.py](order.py) 还复现了自然缺包时的原处理方法。

<a id="reentry"></a>

## [72 · 遮挡解除之后](https://romantrnt.github.io/object-tracking/?lang=zh#reentry)

[模拟](reentry.py) · [滤波器](chain.py) · [180 种配置](reentry.csv) · [5760 行试验](reentry-trials.csv)。每种配置模拟 32 次，每次从 60 到 4200 毫秒，间隔 10 毫秒，共 415 个请求。红外和独立扫描位姿分别延迟 10 和 20 毫秒，测距延迟 50 毫秒。含抖动的情景再加入 0–40 毫秒的离散均匀延迟。[配置](reentry.py)列出五个种子、运动速率、中断边界和抖动种子。每个情景的 32 次试验共用一个时序。在两个偏置模式中，九条距离有两条偏大 450 毫米。延迟观测在采样时刻计算新息，再重放状态与协方差。

要求至少收到一次光学观测，尖端满足 `sqrt(trace(H P Hᵀ)) ≤ 20 毫米`。还可要求最近收到的光学采样不超过 80 毫秒。理想屏蔽在已知中断期间禁止输出。回顾性对照在恢复后逐次扣除相同数量的输出。固定等待只利用从过时到新鲜的转换。测距有偏且使用 80 毫秒规则时，13280 次请求中输出 7072 次。屏蔽和等待 70 毫秒均输出 6848 次，分别有 88 次和 1 次错误。先检验测距新息时，本情景输出 7072 次且没有超限。

中心或尖端超过 20 毫米，或提前 30 毫秒的墙面预测超过 50 毫米时，每个输出只计一次错误。从解除遮挡算起记录首次输出和连续第 5 次合格的时间。缺失输出会中断连续计数。后者只能离线按真值评分，未完成的试验另计。较慢情景全部试验都在 160 毫秒内连续合格五次，但此后仍有 16 次试验共发生 43 个错误。首次连续合格不能保证后续笔画准确。理想信号仅用作模拟对照。以下 Wi-Fi 记录均无配对的光学遮挡标签。

<a id="channel"></a>

## [73 · 空房间里的两分钟](https://romantrnt.github.io/object-tracking/?lang=zh#channel)

Julian Strohmayer 与 Martin Kampel，[Wallhack1.8k v1.0.1](https://doi.org/10.5281/zenodo.13950918) 和[天线研究](https://doi.org/10.1109/ICIP51287.2024.10647666)，2024 年。重新划分数据包和窗口，训练分类器，输出[按链路和阈值汇总的 48 行结果](links-csi.csv)。改编数据保留 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[原始导入](office_import.py) · [离线评分](radio_checks.py)。

L 和 N 区分走廊直视与穿墙路径，B 和 P 区分双菱形天线与带反射板的 PIFA。44 段记录共 737281 行数据包，7543 个整秒中有 7535 个满足至少 80 包且最长间隔不超过 125 毫秒。用每个文件前 55% 内结束的完整窗口训练。在另一条链路上用从 60% 起开始的窗口测试。步行与边走边挥手都算运动。每项比率以对应类别的有效秒数为分母，另列总秒数。

比较使用 12 个信道与信号强度特征的 128 棵极端随机树（种子 12701）和间隔五包与一包的差值中位数之比。后者用每包均方根归一化 52 个幅值。严格大于阈值才触发。源阈值分别为 0.5 和空房记录经验 P99 的上侧次序统计量。仅用目标空房文件的前 120 秒重新设置阈值。12 个方向等权平均。比值方法的误报率从 2.41% 降至 1.24%，召回率从 78.39% 升至 91.66%。这次探索沿用了已查看过的测试尾段，仍需独立地点验证。

[IEEE 802.11bf](https://standards.ieee.org/ieee/802.11bf/11574/) 涉及无线局域网感知流程与[接口](https://ieee802.org/11/Reports/tgbf_update.htm)。感知交换本身不能保证主机获得 CSI、分类器或经标定的六自由度位姿。应核实实际 [ESP32-S3 接口](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/wifi-driver/wifi-vendor-features.html)、训练字段、增益与时间戳处理。这里的记录不能证明符合该修订。

<a id="schedule"></a>

## [74 · 时钟知道答案](https://romantrnt.github.io/object-tracking/?lang=zh#schedule)

Suraj Dubal、Sushma Vispute、Ayush Deshmane 与 Ganesh Ghumare，[ESP32 人员存在检测](https://doi.org/10.17632/zycty7ksky.1)，v1，2026 年。[逐秒标签与预测](schedule.csv)以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 改编。0、1、2 代表空房、有人和运动。“有人”是采集规程中的标签。所有设备时间戳均为零。将 17008 行记录按会话与主机相对时间划分。要求每秒至少八包，含边界的间隔不超过 250 毫秒。994 个整秒均通过。排除 23 个混合秒和 133 个无标签秒。

仅用整数经过秒数训练决策树。信号对照用 128 棵树与七个窗口内统计量，种子 12701。将全部 384 个值视为向量，不假设字节顺序或 IQ 布局。计算归一化幅值波动、包间变化、集中度与对数增益波动。记录 1 训练、记录 2 测试判对 219/414，反向为 207/412。第三段只有 12 个空房秒，评估两次，排除在三类结果之外。[office_import.py](office_import.py) 可复现两项办公室试验。

<a id="prism"></a>

## [75 · 反射来自哪里？](https://romantrnt.github.io/object-tracking/?lang=zh#prism)

Florian Euchner、David Kellner、Phillip Stephan 与 Stephan ten Brink，[ESPARGOS-0007 V1](https://doi.org/10.18419/DARUS-4973)，2025 年。参见 [Passive Channel Charting 表 I](https://arxiv.org/abs/2504.09924v2) 和[采集说明](https://espargos.net/datasets/data/espargos-0007/)。第 75–76 页的[阵列几何](receivers.csv)、[方位](bearings.csv)、[平面估计](radio_checks.json)、[距离](prism.csv)、[信道分数](quiet.csv)和[触发计数](trigger.csv)按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 改编。重算投影，改变高度、评分时刻、标定区间与输出检验。

四个异步发射器、四组同步 2 × 4 阵列，每个单元有 53 个复系数。各系数乘以 `10^(RSSI/20)`。对每个发射器从整段步行数据中去掉两个主右奇异向量分量，种子 12701。以首个未分组的包开始，包含其后一秒内的包及端点。要求四个信号源齐全，保留最后一个不满一秒的组。按发射器分别平均每块阵列的 4 × 4 水平协方差，再对发射器求和。前后向平均后按单源 MUSIC 模型选取单位圆内最接近圆周的根 z。角度观测为 `asin(arg(z)/π)`，启发式权重为 `5 abs(z)^6`。

在各阵列前向与右向坐标中最大化角残差余弦的加权和，先用 100 × 100 网格搜索，再用解析梯度细化。拟合不使用参考 XY。但使用了参考平均高度 −0.50978 米和整段记录的投影，属于离线复现。556 组的平均误差为 0.32213 米，均方根为 0.49886 米，中位数为 0.22715 米，P95 为 0.77479 米。组内平均时刻到末包的中位间隔为 492 毫秒，尚未包括计算和显示。固定高度 −0.50 米时 P95 为 0.77547 米。不能在测试集上挑选最优高度。

<a id="quiet"></a>

## [76 · 空房间里的坐标](https://romantrnt.github.io/object-tracking/?lang=zh#quiet)

使用相同的 [ESPARGOS 记录](https://doi.org/10.18419/DARUS-4973)和原始米制坐标系。在空房 [30, 90) 秒学习各发射器的两个主分量。将运动检测与空间搜索分开。在 −0.50 米高度以 0.12 米网格搜索残余波束功率之和，再以 0.04 米和 0.01 米细化。若没有无目标假设就必然得到位置。2605 个空房测试秒都有四个发射器，都给出了虚假 XY。阈值检测器的误报另计。

比较同一发射器在同一秒内间隔不超过 200 毫秒的相邻数据包。每个发射器计算 `1 − abs(xᴴy)² / ((xᴴx)(yᴴy))` 的中位数，再对四个值取中位数。要求每个发射器至少有一对包。另测投影后能量占比和 RSSI 波动。各阈值取 [120, 480) 秒内 358 个有效安静秒的经验 P99 上侧次序统计量。在 [500, 3105) 秒和另三段记录的完整秒上严格超限才计数。无效秒中断连续计数，保留在总分母中。空房中排除来自未知发射器的一个包，机器人记录中一个包在同一秒内按时间重排。

仅凭残余功率，在 2605 个后续空房秒中触发 1215 秒。去相关触发 26 秒，共 26 个独立起点。要求连续两次超限在本记录中消除了空房误报，却完全漏掉站立状态，并对机器人运动触发三秒。没有同步的手部、射线、光学中断与可见性标签。接入输出规则之前，应在配对记录上检验错误屏蔽的代价和附加延迟。

### 可选的原始数据导入

从上方数据集重建紧凑表格时，将[原始包环境](requirements-raw.txt)和[报告环境](requirements.txt)分开。已测试 Python 3.13、Bash 和 protoc 36.2。在空虚拟环境中从项目根目录运行。以下命令仅重写派生表格。可先复制原表以比较。

将三个 ZIP 放入 `data`。在 `data/array` 保留 [DaRUS](https://doi.org/10.18419/DARUS-4973) V1 的原文件名。所需记录编号为 378510（spec.json）、378511（空房）、378523（行人随机行走）、378524（站立）、378526（机器人绕圈）。脚本会校验文件哈希。[模式脚本](record_schemas.sh)只下载六个 [TensorFlow v2.20.0](https://github.com/tensorflow/tensorflow/tree/v2.20.0/tensorflow/core) 定义与许可证，检查 SHA-256 并生成本地 protobuf 模块。离线使用时以第二个参数给出已有这些文件的源码目录。无需模型、加速器或无线电设备。

```sh
python -m pip install -r docs/requirements-raw.txt
export OPENBLAS_NUM_THREADS=1
python docs/order.py --from-archive data/UTrack3D-main.zip
python docs/office_import.py data/wallhack1.8k.zip data/zycty7ksky-1.zip
bash docs/record_schemas.sh data/parser
PYTHONPATH=data/parser/generated python docs/passive_import.py data/array
```

构建前切回报告环境，再次运行 `python docs/order.py` 和 `python docs/radio_checks.py`。[阵列导入脚本](passive_import.py)检查记录 CRC、维度和类型。浮点舍入与不同平台的线性代数实现可能改变靠近阵列的拟合点。除文件哈希外，还应比较距离和判定结果。JSON、图示、PDF 与网页中的派生数据均保留所引数据集条款。未附原始数据包或论文全文。

<a id="visits"></a>

## [77 · 一面墙，两台设备](https://romantrnt.github.io/object-tracking/?lang=zh#visits)

[打开回放](https://romantrnt.github.io/object-tracking/lab.html?lang=zh&trial=visits-first&k=399)或[选择四个点](https://romantrnt.github.io/object-tracking/lab.html?lang=zh#fixture)。[导出脚本](room_trials.py)检查 [32 张表](room_trials.json)及其[长格式 CSV](room_trials.csv)。在出版目录根部运行以下命令，可对照独立的 [research 分支](https://github.com/romantrnt/object-tracking/tree/bd62a004e52d2f9e13fe5d1e7745581ef6edb8fd)中 48 份已校验的输入文件。常规构建不需要额外克隆。原始存档和条件见[数据与许可](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/DATA.md)。

```sh
python3 docs/room_trials.py
git clone --branch research --single-branch https://github.com/romantrnt/object-tracking.git ../object-tracking-research
git -C ../object-tracking-research switch --detach bd62a004e52d2f9e13fe5d1e7745581ef6edb8fd
python3 docs/room_trials.py --results ../object-tracking-research/vault/lab/results
```

每个地址单独维护入场编号与序号。检查位姿时刻、最后一次光学观测时刻及各分量标志。在 `visits-first` 中从第 399 帧步进至 400 帧。3.99 秒时 OT-17 续画第 2 笔，OT-42 不发坐标。4.00 秒时只有 OT-42 开始第 3 笔。对照[协议测试](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/test_wire.py)与 [14 组记录](replay.csv)。30 和 80 毫秒阈值属于本试验策略。

[3.99 s](https://romantrnt.github.io/object-tracking/lab.html?lang=zh&trial=visits-first&k=399) · [wire.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/wire.py) · [DP-001/parity.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/DP-001/parity.csv)

<a id="capacity"></a>

## [78 · 两台设备能共用房间设施吗？](https://romantrnt.github.io/object-tracking/?lang=zh#capacity)

双机与单机调度均采用相同的 40 毫秒周期。对 16 路结果和两种遍历顺序做精确对照。先合并两端记录的同一次通信，再计算每秒测距次数。[MILUV 飞行数据](https://arxiv.org/abs/2504.14376)用于核对计数方法。实际控制器容量仍需实测。

[MILUV](https://doi.org/10.25452/figshare.plus.28386041.v1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [MT-002/transactions.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/MT-002/transactions.csv)

<a id="assignment"></a>

## [79 · ID 正确，设备却错了](https://romantrnt.github.io/object-tracking/?lang=zh#assignment)

交叉时交换编码 1.33 秒。区分无法读取和读到另一设备的合法编码。第二组试验比较独立识别的扫描观测与两路同时出错的情况。先统计**输入**错配，再评价输出尖端。仅凭合法地址无法发现调换。

[4.27 s](https://romantrnt.github.io/object-tracking/lab.html?lang=zh&trial=identity-swap&k=427) · [corroborate.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/corroborate.py) · [DC-002/streams.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/DC-002/streams.csv)

<a id="deadline"></a>

## [80 · 显示时刻的位姿](https://romantrnt.github.io/object-tracking/?lang=zh#deadline)

将两种预测与同一显示时刻的真值对照。10 毫秒试验在 51,136 次请求中取得 30,528 次当前输出。另用实测处理时间驱动模拟队列。把 `finish` 中的 P50、P95 和 P99 与 `cpu` 的同时交付数一起读。两者均未计入投影扫描。

[delivery.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/delivery.py) · [DT-001/latency.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/DT-001/latency.csv) · [DX-001/summary.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/DX-001/summary.csv)

<a id="veto"></a>

## [81 · 何时应停笔？](https://romantrnt.github.io/object-tracking/?lang=zh#veto)

理想指示器预先知道遮挡区间。首组九次错误都发生在其关闭之后。新一组使用精确配准，再等 20 毫秒会舍弃 875 个正确点。在场的 102,272 次请求中有 60,160 次输出，42,112 次未输出。已发结果零错误仍未达到全时目标。

[cue_pair.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/cue_pair.py) · [PC-001/summary.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/PC-001/summary.csv) · [GR-001/summary.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/GR-001/summary.csv)

<a id="registration"></a>

## [82 · 房间原点在哪里？](https://romantrnt.github.io/object-tracking/?lang=zh#registration)

对两组四点布局施加相同扰动。用 4,096 次抽样比较拟合残差与 27 个独立目标的位移。所有控制点共同平移 30 毫米时两台设备仍能一致。应当用独立控制点验证坐标系。参见 [Fitzpatrick、West 与 Maurer](https://doi.org/10.1109/42.736021)。

[registration.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/registration.py) · [GH-001/registration.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/GH-001/registration.csv) · [GR-001/expected.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/GR-001/expected.csv)

<a id="bench"></a>

## [83 · 台架上的四个点](https://romantrnt.github.io/object-tracking/?lang=zh#bench)

枚举全部 4,845 种四点组合。对 120 个文件分别拟合不含反射的旋转和平移，用其余 16 个点评分。组合复用测量数据，因此组合数不能当成独立试验数。[浏览器求解器](../web/geometry.js)与 Python 使用相同坐标。

[Federico Salerno · v2](https://doi.org/10.17632/jxww2xj2dr.2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [4 / 20](https://romantrnt.github.io/object-tracking/lab.html?lang=zh#fixture) · [allsets.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/metrology/allsets.py) · [TG-001/summary.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/TG-001/summary.csv)

<a id="clearance"></a>

## [84 · 探杆会碰到夹具吗？](https://romantrnt.github.io/object-tracking/?lang=zh#clearance)

初始握柄半径 10 毫米，杆半径 1.25 毫米。倾角 10° 时比较 0、0.25 和 0.5 毫米的径向余量。仅按精度选点会选中 27 号孔，竖直握柄也与标称表面相交。此处把假设握柄与夹具网格比较，尚未测试受力及磨损。

[Federico Salerno · v2](https://doi.org/10.17632/jxww2xj2dr.2) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [10°](https://romantrnt.github.io/object-tracking/lab.html?lang=zh&points=9-21-28-32&margin=0.25&cone=10#fixture) · [margin.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/metrology/margin.py) · [TR-001/robust.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/TR-001/robust.csv)

<a id="symbols"></a>

## [85 · 相机能读出两个编码吗？](https://romantrnt.github.io/object-tracking/?lang=zh#symbols)

每组对照固定内参、栅格相位、轨迹与检测器。交换远近路径上的编码，再移走第二台作对照。统计读出数与错误标识数。另一编码可见也不能填补本设备的缺失。

[Wang & Olson](https://doi.org/10.1109/IROS.2016.7759617) · [OpenCV](https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html) · [MC-001/contrast.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/MC-001/contrast.csv)

<a id="exposure"></a>

## [86 · 快门开启期间](https://romantrnt.github.io/object-tracking/?lang=zh#exposure)

模拟同步曝光并固定 2 米基线。每种配置统计 400 个设备帧，保留立体匹配失败的样本。比较原始角点、边缘优化和整体图案拟合。采集时刻的评分不含计算开销。图案拟合已知标记几何。

[Kallwies et al.](https://doi.org/10.1109/ICRA40945.2020.9197427) · [photo.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/markers/photo.py) · [MF-001/scores.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/MF-001/scores.csv)

<a id="defocus"></a>

## [87 · 离焦与运动](https://romantrnt.github.io/object-tracking/?lang=zh#defocus)

在相同延时下比较固定与拟合边缘宽度，分开评估失焦和运动。再按实测双目处理时间计费。每个条件的 32 组噪声共用一个图像序列，无法估计不同相机之间的变异。

[focus.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/markers/focus.py) · [XE-003/counts.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/XE-003/counts.csv) · [YA-001/cost.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/YA-001/cost.csv)

<a id="square"></a>

## [88 · 边长 88 毫米的方形](https://romantrnt.github.io/object-tracking/?lang=zh#square)

先独立三角化各角点，再与标称 88 毫米边长比较。匹配两种算法共同检出的双目标记并保留总帧数。第二段记录中 P95 从 1.401 增至 1.445 毫米，第一段的改进无法直接推广。

[Schubert et al. · TUM VI](https://arxiv.org/abs/1804.06120) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [grid_rays.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/markers/grid_rays.py) · [YG-001/matched.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/YG-001/matched.csv)

<a id="stationary-noise"></a>

## [89 · 静止两秒](https://romantrnt.github.io/object-tracking/?lang=zh#stationary-noise)

对全部 79,964,381 个静止样本计算重叠 Allan 偏差。分开改变斜率约束和标定时刻。积分试验的运动学初值精确已知，局部标定还需此前十秒确定静止。在这些条件下，两秒峰值的 P95 为 8.30 毫米。

[Schubert et al. · TUM VI](https://arxiv.org/abs/1804.06120) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [AV-001/fit.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/AV-001/fit.csv) · [BA-001/stats.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/BA-001/stats.csv)

<a id="bearings"></a>

## [90 · 一个方向缺少什么信息？](https://romantrnt.github.io/object-tracking/?lang=zh#bearings)

静止时竖直视线对偏航不敏感。±1° 的两个姿态使落点相隔 174.55 毫米。加入噪声后固定中心，把四次观测分为两组，仅改变夹角。此处只考察直达路径。[Wi-Drone](https://doi.org/10.1145/3498361.3538936)还利用主动阵列及反射路径。

[Markley](https://ntrs.nasa.gov/citations/19990052720) · [directions.py](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/directions.py) · [BR-001/bearings.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/BR-001/bearings.csv)

<a id="echoes"></a>

## [91 · 两个无名回波](https://romantrnt.github.io/object-tracking/?lang=zh#echoes)

交换两台实物的名称并保留有标识的 IMU 流，逐链路比较无序的路径长度与多普勒对。即使八个接收端能区分路径，仍允许两种身份分配。这里假设同时入场且无先验。可靠的初始绑定会改变问题。

[Widar2.0](https://doi.org/10.1145/3210240.3210314) · [Widar3.0](https://doi.org/10.1145/3307334.3326081) · [BR-001/anonymous.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/BR-001/anonymous.csv)

<a id="actions"></a>

## [92 · 换一个房间还能识别吗？](https://romantrnt.github.io/object-tracking/?lang=zh#actions)

对同一批 2,236 段记录分别留出重复试次和同时留出人员与地点。每一折只在训练集拟合变换。对比树模型、MiniRocket 与时间打乱的记录。55.55% 对应七类动作。数据未标注尖端、射线或光学失效时刻。

[Wen et al.](https://doi.org/10.1016/j.adhoc.2026.104192) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [MiniRocket](https://doi.org/10.1145/3447548.3467231) · [SQ-001/scores.csv](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/results/SQ-001/scores.csv)

### 如何区分 Wi-Fi 证据？

**测量装置不同。** [Wi-Vi](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf) 使用同步软件无线电检测运动并计数。[RF-Pose](https://doi.org/10.1109/CVPR.2018.00768) 用专用 FMCW 雷达估计人体关键点。[Person-in-WiFi](https://openaccess.thecvf.com/content_ICCV_2019/papers/Wang_Person-in-WiFi_Fine-Grained_Person_Perception_Using_WiFi_ICCV_2019_paper.pdf) 和 [DensePose From WiFi](https://arxiv.org/abs/2301.00250v1) 使用 Wi-Fi 信道信息和视觉监督，数据来源有重叠。DensePose 预印本的未掩膜表面指标在跨布局测试中从 45.3 降至 25.4 dpAP。该指标没有长度单位。

**测试范围。** [SenseFi](https://pmc.ncbi.nlm.nih.gov/articles/PMC10028433/)、[CSI-Bench](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f7c68372b3d39e8d7a093eb2edaaad87-Abstract-Datasets_and_Benchmarks_Track.html) 和 [Widar3.0](https://doi.org/10.1145/3307334.3326081) 用于设计迁移测试。动作实验使用 [ESP-Fi HAR](https://github.com/AutoSmartGroup/ESP-Fi-HAR/tree/c8bf6aa0d680fa02695c85a82b05e79b3ebb10c4) 记录。第 75–76 页的位置与空房试验使用 ESPARGOS。第 81 和 91 页分别考察两种极限情况：完全准确的遮挡报警，以及路径完全已知但身份未知的回波。

**采集与应用。** [Intel 5300 CSI Tool](https://dhalperi.github.io/linux-80211n-csitool/installation.html)、[Nexmon CSI](https://github.com/seemoo-lab/nexmon_csi/blob/master/README.md#L9-L14) 和 [esp-csi](https://github.com/espressif/esp-csi/tree/8633d67152db2808f141cc1595970aa9cf406045) 在支持的设备上导出不同的信道记录。[ESPectre](https://github.com/francescopace/espectre/blob/9da5532bdbd8885b368ab5c7f4316e9329417207/README.md) 和 [RuView](https://github.com/ruvnet/RuView/blob/ac573401e290f894bae13bf01d4b7cbda71b5995/README.md) 展示应用接口。比较前应核对芯片、固件、包速率、时钟和独立标注。未运行这些驱动，也未把显示的骨架用作计量参考。
