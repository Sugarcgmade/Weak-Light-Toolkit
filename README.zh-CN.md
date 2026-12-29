<div align="center">

# Weak-Light-Toolkit

**开源弱光仿真场景生成与经典图像分解工具箱。**

[English](./README.md) | **简体中文**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square)](#30-秒快速开始)
[![场景生成](https://img.shields.io/badge/场景生成-5_独立噪声流-1B4F72?style=flat-square)](#模块一弱光合成场景生成器)
[![图像分解](https://img.shields.io/badge/图像分解-9_种经典方法-0F766E?style=flat-square)](#模块二经典图像分解算法库)
[![测试](https://img.shields.io/badge/测试-21_项通过-2E86C1?style=flat-square)](#验证与测试)
[![定位](https://img.shields.io/badge/定位-公开基建工具箱-64748B?style=flat-square)](#核心设计保障)

[快速开始](#30-秒快速开始) · [架构总览](#架构总览) · [效果演示](#效果演示) · [场景生成](#模块一弱光合成场景生成器) · [图像分解](#模块二经典图像分解算法库) · [目录结构](#仓库结构) · [验证测试](#验证与测试)

</div>

---

**Weak-Light-Toolkit** 将弱光合成场景生成器与 9 种经典图像分解方法整合为一套开箱即用、结果可精确复现的公开工具箱。

只需一份 YAML 配置即可生成带 `float32` 真值的弱光观测帧，并在仓库根目录直接调用多尺度、矩阵低秩或张量分解算法（`float64` 精度）完成分量分析，无需手动配置 `PYTHONPATH`。

<p align="center" id="架构总览">
  <img src="./assets/architecture.zh-CN.png" alt="Weak-Light-Toolkit 双模块架构总览" width="100%" />
</p>

## 核心设计保障

| 保障原则 | 工程实现 |
| :--- | :--- |
| **确定性与消融隔离** | 由 `experiment.seed` 派生永久编号的独立 `RandomStream`，开关任意一种噪声机制都不会扰动其他机制的随机场。 |
| **数值真值优先** | 科学计算与真值统一保存为未裁剪的 `.npy`、`.npz` 和 `float32` TIFF；`.png` 严格仅作可视化预览，避免独立归一化误差。 |
| **公开与私有边界清晰** | 本仓库仅包含通用仿真基建与经典分解算法；私有核心检测算法、硬件标定工程与未公开实验结果独立维护。 |

---

## 30 秒快速开始

```powershell
# 1. 安装依赖
python -m pip install -r requirements.txt

# 2. 运行端到端串联示例：五噪声弱光场景 → Starlet 4 层 B3 小波分解
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml
```

每次运行自动写入 `outputs/` 下的独立目录（Git 默认忽略）：
- `outputs/pipeline_demo/scene/`：`config.yaml`、`数组/*.npy`（`float32`）、`预览图/*.png` 及 `标注/` 峰值掩膜与矩形框 JSON。
- `outputs/pipeline_demo/wavelet/`：`实际系数.npz`（`float64`）、`对比图.png`、`参数.json` 与各层分量预览图。

---

## 效果演示

<p align="center">
  <img src="./assets/visual-showcase.zh-CN.png" alt="Weak-Light-Toolkit 六形态光斑与小波分解实跑效果" width="100%" />
</p>

- **上排（ROW 1）**：由 `configs/spot_*.yaml` 实时生成的六种等通量合成光斑形态（中心 `37×37` 裁剪，`inferno` 伪彩）。
- **下排（ROW 2）**：由 `configs/sensor_noise_test.yaml` 实时生成并执行 4 层 B3 Starlet 小波分解（中心 `65×65` 裁剪），高频噪声与热像素被分离至 `D1`/`D2`，平滑渐变背景收敛于 `C4`。

---

## 模块一：弱光合成场景生成器

每次生成严格输出 4 个形状为 `[1, H, W]` 的 `float32` 数组，始终满足 **`clean == signal + background`**。传感器噪声仅修改 `observed`，按固定物理顺序叠加：

```text
clean  →  PRNU  →  光子泊松噪声  →  暗电流  →  热像素  →  高斯读出噪声  →  observed
```

### 核心能力

| 组成 | 支持选项 | 说明 |
| :--- | :--- | :--- |
| **光斑形态** | `gaussian`、`flat_top`、`ring`、`double_lobe`、`comet`、`moffat` | 支持峰值 / 总通量归一化、亚像素 `(x, y)` 中心与旋转角 |
| **背景类型** | `black`、`constant`、`gradient` | 支持水平或垂直线性渐变，范围 `[0, 1]` |
| **噪声机制** | PRNU、泊松、暗电流、热像素、高斯读出 | 各自独立 `RandomStream` 编号，由 `experiment.seed` 精确复现 |
| **导出格式** | 标准 `.npy` 实验包 · WeakLightLab `float32` TIFF | 自动附带二值峰值掩膜（峰值 1% 阈值）、外接矩形 JSON 与 `metadata.json` |

### 内置示例配置（`configs/`）

| 配置文件 | 用途说明 |
| :--- | :--- |
| [`single_target.yaml`](./configs/single_target.yaml) | 黑背景单高斯目标基础示例 |
| [`background_test.yaml`](./configs/background_test.yaml) | 线性渐变背景验证 |
| [`noise_test.yaml`](./configs/noise_test.yaml) | 仅启用高斯读出噪声 |
| [`sensor_noise_test.yaml`](./configs/sensor_noise_test.yaml) | 组合启用全部 5 种传感器噪声机制 |
| `spot_*.yaml`（6 份） | 等通量六种光斑形态对照（`gaussian`、`flat_top`、`ring`、`double_lobe`、`comet`、`moffat`） |

<details>
<summary>展开更多场景生成命令</summary>

```powershell
# 生成标准单实验目录
python examples/generate_example.py configs/single_target.yaml

# 导出 WeakLightLab 格式多样本数据集（float32 TIFF + 掩膜 + 矩形标注）
python examples/generate_example.py configs/single_target.yaml --dataset-name Demo_Dataset --sample-config configs/sensor_noise_test.yaml

# 导出五种单机制传感器噪声残差图谱
python examples/generate_noise_gallery.py

# 生成无噪声 / 普通噪声 / 复杂噪声三联对比图
python examples/generate_three_noise_comparison.py

# 重新渲染本 README 使用的双语架构图与效果图
python examples/render_readme_assets.py
```

</details>

完整 YAML 字段定义、默认值、校验限制与标注规则见 [`docs/config-reference.md`](./docs/config-reference.md)。

---

## 模块二：经典图像分解算法库

全部 9 种方法统一以 **`float64` 灰度**（RGB 权重 `0.299R + 0.587G + 0.114B`）进行计算，每次在 `outputs/` 下新建唯一运行目录（可通过 `--output-dir` 自定义）。

| 方法类别 | 算法名称 | 核心输出 / 定位 | 目录位置 |
| :--- | :--- | :--- | :--- |
| **多尺度与频域** | **Starlet 小波分解** | 默认 4 层 B3 样条（`D1` 权重 0.5），精确加性分量 `D1..Dk` 与 `Ck` | `decomposition/wavelet/` |
| **多尺度与频域** | **2D FFT / BEMD** | 频域高低频分离与二维经验模态（`BIMF`）分量提取 | `decomposition/freq_emd/` |
| **矩阵分解** | **SVD 分解** | 秩一模态分解与指定阶数重构 | `decomposition/svd/` |
| **矩阵分解** | **PCA 分解** | 主成分模式提取、能量分布与投影重构 | `decomposition/pca/` |
| **矩阵分解** | **LRSD（Stable PCP）** | 低秩 `L` + 稀疏 `S` + 剩余 `N` 分离，由 `--epsilon` 控制残差范数上限 | `decomposition/lrsd/` |
| **张量与 Hankel** | **Patch Tensor** | 非局部相似块三阶张量堆叠与响应图 | `decomposition/patch_tensor/` |
| **张量与 Hankel** | **Hankel → SVD** | 滑窗 Hankel 矩阵提升与奇异值分解 | `decomposition/hankel_lifting/` |
| **张量与 Hankel** | **Hankel → Tucker** | 四阶 Tucker / HOSVD 低秩张量近似 | `decomposition/hankel_tucker/` |
| **张量与 Hankel** | **Hankel → CP** | 四阶 CP-ALS 低秩张量近似 | `decomposition/hankel_cp/` |

<details>
<summary>展开全部 9 种分解方法 CLI 速查命令</summary>

```powershell
# 多尺度与频域
python decomposition/wavelet/main.py samples/complex_noise.png
python decomposition/freq_emd/main.py samples/complex_noise.png --emd-max-side 64 --no-show

# 矩阵分解
python decomposition/svd/svd_decomposition.py samples/complex_noise.png --no-show
python decomposition/pca/pca_decomposition.py samples/complex_noise.png --no-show
python decomposition/lrsd/main.py samples/complex_noise.png --epsilon 1000 --max-side 32

# 张量与 Hankel 提升
python decomposition/patch_tensor/patch_tensor.py samples/complex_noise.png --stride 4 --no-show
python decomposition/hankel_lifting/hankel_lifting.py samples/complex_noise.png --stride 4 --no-show
python decomposition/hankel_tucker/hankel_tucker.py samples/ordinary_noise.png --no-show
python decomposition/hankel_cp/hankel_cp.py samples/ordinary_noise.png --no-show
```

任意命令附加 `--help` 可查看完整参数说明。`samples/` 内置 `clean.png`、`ordinary_noise.png` 与 `complex_noise.png` 三张合成演示图。

</details>

---

## 仓库结构

```text
Weak-Light-Toolkit/
├── assets/                   # 中英文架构总览图与实跑效果展示图
├── scene_generator/          # YAML 解析、光斑核、背景、独立噪声流与导出模块
├── decomposition/            # 9 种经典图像分解方法与共享 io_utils.py
├── configs/                  # 10 份可运行 YAML 场景配置
├── examples/                 # 端到端串联示例、噪声图谱与 README 配图渲染脚本
├── samples/                  # 合成灰度演示图像
├── docs/                     # 完整 YAML 参数与合成标注规范
├── tests/                    # 标注校验、数学不变量与 CLI 隔离回归测试
├── outputs/                  # 运行输出目录（Git 默认忽略）
├── requirements.txt          # 统一 Python 依赖
├── AGENTS.md                 # 工程不变量与协作规范
├── README.md                 # 英文主页说明
└── README.zh-CN.md           # 简体中文主页说明
```

---

## 验证与测试

提交改动前请在仓库根目录运行：

```powershell
python -m compileall -q scene_generator decomposition examples tests
python -m unittest discover -s tests -v
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml --output-dir outputs/_smoke_test
```

工程不变量与数据集兼容规则详见 [`AGENTS.md`](./AGENTS.md)。
