<div align="center">

# Weak-Light-Toolkit

**开源弱光仿真场景生成与经典图像分解工具箱。**

[English](./README.md) | **简体中文**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square)](#快速开始)
[![Modules](https://img.shields.io/badge/模块-场景生成_%2B_9_种分解方法-0F766E?style=flat-square)](#图像分解方法)
[![Tests](https://img.shields.io/badge/测试-unittest-2E86C1?style=flat-square)](#代码验证)

[快速开始](#快速开始) · [弱光场景生成器](#弱光场景生成器) · [图像分解方法](#图像分解方法) · [仓库结构](#仓库结构)

</div>

---

**Weak-Light-Toolkit** 将原来的 `Weak-Light-Scene-Generator` 与 `Weak-Light-Vision-Lab` 合并为一个可复现的公开工具箱，形成完整的「仿真造图 → 分解分析」闭环：

1. **生成（`scene_generator/`）**：按 YAML 配置生成确定性弱光场景（严格保持 `clean == signal + background`），支持多种光斑形态与 5 种独立随机流传感器噪声。
2. **分解（`decomposition/`）**：内置 9 种经典矩阵、变换与张量分解方法，统一输出 `float64` 数值结果与可视化对比图。

> 私有核心检测算法、硬件标定工程与未公开实验结果保留在独立私有仓库中，不进入本公开仓库。

## 快速开始

```powershell
# 1. 安装依赖
python -m pip install -r requirements.txt

# 2. 运行端到端串联示例：生成五噪声弱光图并执行 Starlet 小波分解
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml
```

结果自动写入 `outputs/` 下的新建目录（Git 默认忽略）：
- `outputs/pipeline_demo/scene/`：`config.yaml`、`数组/*.npy`（`float32`）、`预览图/*.png` 及 `标注/` 掩膜与矩形框。
- `outputs/pipeline_demo/wavelet/`：`实际系数.npz`（`float64`）、`对比图.png`、`参数.json` 与各分量预览图。

## 弱光场景生成器

每次生成返回 4 个 `float32` 数组（形状 `[1, H, W]`），严格满足 `clean == signal + background`。传感器噪声仅作用于 `observed`，按固定顺序叠加：

```text
clean → PRNU → 光子泊松噪声 → 暗电流 → 热像素 → 高斯读出噪声 → observed
```

每种噪声机制使用独立编号的 `RandomStream`，由 `experiment.seed` 唯一决定，保证开关无关机制时其他随机场不变。

### 常用命令

```powershell
# 生成标准实验目录
python examples/generate_example.py configs/single_target.yaml

# 导出 WeakLightLab 格式多样本数据集（float32 TIFF + 掩膜 + 矩形标注）
python examples/generate_example.py configs/single_target.yaml --dataset-name Demo_Dataset --sample-config configs/sensor_noise_test.yaml

# 导出五种单机制噪声残差对比图谱
python examples/generate_noise_gallery.py

# 生成无噪声 / 普通噪声 / 复杂噪声三联对比图
python examples/generate_three_noise_comparison.py
```

### 示例配置（`configs/`）

| 配置文件 | 用途 |
| :--- | :--- |
| [`single_target.yaml`](./configs/single_target.yaml) | 黑背景单高斯目标 |
| [`background_test.yaml`](./configs/background_test.yaml) | 线性渐变背景测试 |
| [`noise_test.yaml`](./configs/noise_test.yaml) | 仅启用高斯读出噪声 |
| [`sensor_noise_test.yaml`](./configs/sensor_noise_test.yaml) | 组合启用全部 5 种传感器噪声 |
| `spot_gaussian.yaml`、`spot_flat_top.yaml`、`spot_ring.yaml`、`spot_double_lobe.yaml`、`spot_comet.yaml`、`spot_moffat.yaml` | 等通量六种光斑形态对照 |

完整 YAML 字段、取值限制与数据集格式说明见 [`docs/config-reference.md`](./docs/config-reference.md)。

## 图像分解方法

所有分解方法统一以 `float64` 灰度（RGB 权重 `0.299R + 0.587G + 0.114B`）进行计算，每次在 `outputs/` 下新建唯一运行目录（可通过 `--output-dir` 自定义）。

| 方法 | 命令入口 |
| :--- | :--- |
| **Starlet 小波分解**（默认 4 层 B3，`D1` 权重 0.5） | `python decomposition/wavelet/main.py samples/complex_noise.png` |
| **低秩与稀疏分解（Stable PCP）** | `python decomposition/lrsd/main.py samples/complex_noise.png --epsilon 1000 --max-side 32` |
| **SVD 分解** | `python decomposition/svd/svd_decomposition.py samples/complex_noise.png --no-show` |
| **PCA 分解** | `python decomposition/pca/pca_decomposition.py samples/complex_noise.png --no-show` |
| **FFT / BEMD 分解** | `python decomposition/freq_emd/main.py samples/complex_noise.png --emd-max-side 64 --no-show` |
| **相似块张量（Patch Tensor）** | `python decomposition/patch_tensor/patch_tensor.py samples/complex_noise.png --stride 4 --no-show` |
| **Hankel 提升 → SVD** | `python decomposition/hankel_lifting/hankel_lifting.py samples/complex_noise.png --stride 4 --no-show` |
| **Hankel → Tucker（HOSVD）** | `python decomposition/hankel_tucker/hankel_tucker.py samples/ordinary_noise.png --no-show` |
| **Hankel → CP（ALS）** | `python decomposition/hankel_cp/hankel_cp.py samples/ordinary_noise.png --no-show` |

任意入口加 `--help` 可查看完整参数。`samples/` 提供合成演示图 `clean.png`、`ordinary_noise.png`、`complex_noise.png`。

> 提示：数值计算与重构误差分析请直接读取 `.npy` / `.npz` 文件，勿用经过独立归一化的 `.png` 预览图计算亮度变化。

## 仓库结构

```text
Weak-Light-Toolkit/
├── scene_generator/      # YAML 解析、光斑核、背景、独立噪声流与数据导出
├── decomposition/        # 9 种经典图像分解方法与共享 io_utils.py
├── configs/              # 10 份可运行 YAML 场景配置
├── examples/             # 独立脚本与端到端串联示例 generate_and_decompose.py
├── samples/              # 合成灰度演示图像
├── docs/                 # 详细配置与合成标注说明（config-reference.md）
├── tests/                # 标注、数学不变量与 CLI 隔离回归测试
├── outputs/              # 运行输出目录（Git 默认忽略）
├── requirements.txt      # 统一 Python 依赖
├── AGENTS.md             # 工程不变量与验证规则
├── README.md             # 英文说明
└── README.zh-CN.md       # 简体中文说明
```

## 代码验证

```powershell
python -m compileall -q scene_generator decomposition examples tests
python -m unittest discover -s tests -v
```
