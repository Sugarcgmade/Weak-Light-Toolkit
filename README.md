<div align="center">

# Weak-Light-Toolkit

**Open-source synthetic weak-light scene generation & classical image decomposition toolkit.**

**English** | [简体中文](./README.zh-CN.md)

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square)](#quickstart)
[![Modules](https://img.shields.io/badge/Modules-Scene_Generator_%2B_9_Decomposers-0F766E?style=flat-square)](#image-decomposition-methods)
[![Tests](https://img.shields.io/badge/Tests-unittest-2E86C1?style=flat-square)](#verification)

[Quickstart](#quickstart) · [Scene Generator](#synthetic-scene-generator) · [Decomposition Methods](#image-decomposition-methods) · [Repository Structure](#repository-structure)

</div>

---

**Weak-Light-Toolkit** merges [`Weak-Light-Scene-Generator`](https://github.com/Sugarcgmade/Weak-Light-Toolkit) and `Weak-Light-Vision-Lab` into a single, reproducible public toolkit:

1. **Generate** deterministic weak-light scenes (`clean = signal + background`) with configurable spot morphologies and 5 independent sensor noise streams.
2. **Decompose** synthetic or external images using 9 classical matrix, transform, and tensor decomposition methods with `float64` numeric outputs and visual comparison plots.

> Private target-detection algorithms, real hardware calibration, and unpublished experimental results live in separate private repositories.

## Quickstart

```powershell
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Run the end-to-end demo: generate a noisy scene and decompose it with Starlet wavelets
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml
```

Results are written to fresh directories under `outputs/` (ignored by Git):
- `outputs/pipeline_demo/scene/` — `config.yaml`, `数组/*.npy` (`float32`), `预览图/*.png`, and `标注/` masks & ROIs.
- `outputs/pipeline_demo/wavelet/` — `实际系数.npz` (`float64`), `对比图.png`, `参数.json`, and component previews.

## Synthetic Scene Generator

All YAML configs return four `float32` arrays shaped `[1, H, W]` with the invariant `clean == signal + background`. Only `observed` receives sensor noise, applied in order:

```text
clean -> PRNU -> Poisson shot noise -> Dark current -> Hot pixels -> Gaussian readout noise -> observed
```

Each mechanism draws from a fixed, isolated `RandomStream` derived from `experiment.seed`.

### Common Commands

```powershell
# Standard experiment export
python examples/generate_example.py configs/single_target.yaml

# Export multi-sample WeakLightLab dataset (float32 TIFF + masks + ROIs)
python examples/generate_example.py configs/single_target.yaml --dataset-name Demo_Dataset --sample-config configs/sensor_noise_test.yaml

# Single-mechanism sensor noise gallery
python examples/generate_noise_gallery.py

# Three-panel comparison (clean / ordinary / complex noise)
python examples/generate_three_noise_comparison.py
```

### Example Configs (`configs/`)

| Config | Description |
| :--- | :--- |
| [`single_target.yaml`](./configs/single_target.yaml) | Single Gaussian target on black background |
| [`background_test.yaml`](./configs/background_test.yaml) | Linear gradient background test |
| [`noise_test.yaml`](./configs/noise_test.yaml) | Gaussian readout noise only |
| [`sensor_noise_test.yaml`](./configs/sensor_noise_test.yaml) | Combined 5-mechanism sensor noise |
| `spot_gaussian.yaml`, `spot_flat_top.yaml`, `spot_ring.yaml`, `spot_double_lobe.yaml`, `spot_comet.yaml`, `spot_moffat.yaml` | Equal-flux morphology comparison spots |

See [`docs/config-reference.md`](./docs/config-reference.md) for the complete YAML schema, constraints, and dataset export format.

## Image Decomposition Methods

All methods read grayscale images as `float64` (`0.299R + 0.587G + 0.114B`) and create a unique run directory under `outputs/` (override with `--output-dir`).

| Method | Entry Command |
| :--- | :--- |
| **Starlet Wavelet** (default 4-level B3, `D1` weight 0.5) | `python decomposition/wavelet/main.py samples/complex_noise.png` |
| **LRSD (Stable PCP)** | `python decomposition/lrsd/main.py samples/complex_noise.png --epsilon 1000 --max-side 32` |
| **SVD** | `python decomposition/svd/svd_decomposition.py samples/complex_noise.png --no-show` |
| **PCA** | `python decomposition/pca/pca_decomposition.py samples/complex_noise.png --no-show` |
| **FFT / BEMD** | `python decomposition/freq_emd/main.py samples/complex_noise.png --emd-max-side 64 --no-show` |
| **Patch Tensor** | `python decomposition/patch_tensor/patch_tensor.py samples/complex_noise.png --stride 4 --no-show` |
| **Hankel Lifting → SVD** | `python decomposition/hankel_lifting/hankel_lifting.py samples/complex_noise.png --stride 4 --no-show` |
| **Hankel → Tucker (HOSVD)** | `python decomposition/hankel_tucker/hankel_tucker.py samples/ordinary_noise.png --no-show` |
| **Hankel → CP (ALS)** | `python decomposition/hankel_cp/hankel_cp.py samples/ordinary_noise.png --no-show` |

Pass `--help` to any entry script for full flags. Synthetic sample images (`clean.png`, `ordinary_noise.png`, `complex_noise.png`) live in `samples/`.

> Note: Numeric calculations should always use `.npy`/`.npz` arrays rather than independently normalized `.png` previews.

## Repository Structure

```text
Weak-Light-Toolkit/
├── scene_generator/      # YAML loader, kernels, backgrounds, noise streams, exporters
├── decomposition/        # 9 classical decomposition methods + shared io_utils.py
├── configs/              # 10 runnable YAML scene configurations
├── examples/             # Standalone scripts & end-to-end generate_and_decompose.py
├── samples/              # Synthetic grayscale demo images
├── docs/                 # Detailed YAML & annotation specification (config-reference.md)
├── tests/                # Annotation, mathematical invariant, and CLI isolation tests
├── outputs/              # Generated results (ignored by Git)
├── requirements.txt      # Unified Python dependencies
├── AGENTS.md             # Engineering invariants & verification rules
├── README.md             # English overview
└── README.zh-CN.md       # Simplified Chinese overview
```

## Verification

```powershell
python -m compileall -q scene_generator decomposition examples tests
python -m unittest discover -s tests -v
```
