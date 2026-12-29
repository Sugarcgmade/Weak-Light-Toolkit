<div align="center">

# Weak-Light-Toolkit

**Open-source synthetic weak-light scene generation & classical image decomposition toolkit.**

**English** | [简体中文](./README.zh-CN.md)

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square)](#30-second-quickstart)
[![Scene Generator](https://img.shields.io/badge/Scene_Generator-5_Noise_Streams-1B4F72?style=flat-square)](#module-1-synthetic-scene-generator)
[![Decomposers](https://img.shields.io/badge/Decomposers-9_Classical_Methods-0F766E?style=flat-square)](#module-2-classical-image-decomposition)
[![Tests](https://img.shields.io/badge/Tests-21_Passed-2E86C1?style=flat-square)](#verification)
[![Scope](https://img.shields.io/badge/Scope-Public_Toolkit-64748B?style=flat-square)](#why-this-toolkit)

[Quickstart](#30-second-quickstart) · [Architecture](#architecture) · [Visual Showcase](#visual-showcase) · [Scene Generator](#module-1-synthetic-scene-generator) · [Decomposition](#module-2-classical-image-decomposition) · [Structure](#repository-structure) · [Verification](#verification)

</div>

---

**Weak-Light-Toolkit** consolidates synthetic weak-light scene generation and 9 classical image decomposition methods into one reproducible, zero-config Python toolkit.

Generate physically ordered sensor noise and exact `float32` ground truth from YAML, then decompose observed frames in `float64` with multiscale, matrix, or tensor methods — all straight from the repository root.

<p align="center" id="architecture">
  <img src="./assets/architecture.png" alt="Weak-Light-Toolkit Dual-Module Architecture" width="100%" />
</p>

## Why This Toolkit

| Guarantee | What It Means in Practice |
| :--- | :--- |
| **Deterministic & Ablation-Safe** | `experiment.seed` derives isolated, permanently numbered `RandomStream`s. Toggling one noise mechanism never perturbs the random fields of unrelated mechanisms. |
| **Numeric-First Contract** | Computation and ground truth stay in unclipped `.npy`, `.npz`, and `float32` TIFF arrays. `.png` images are strictly visual previews, preventing normalization errors. |
| **Clean Public / Private Split** | Ships general-purpose simulation and classical decomposition infrastructure only. Private detection algorithms, hardware calibration, and unpublished experiments live separately. |

---

## 30-Second Quickstart

```powershell
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Run the end-to-end demo: 5-noise weak-light scene → Starlet 4-level B3 wavelet
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml
```

No `PYTHONPATH` setup is required. Each run writes to isolated directories under `outputs/` (ignored by Git):
- `outputs/pipeline_demo/scene/` — `config.yaml`, `数组/*.npy` (`float32`), `预览图/*.png`, and `标注/` peak masks & ROI JSON.
- `outputs/pipeline_demo/wavelet/` — `实际系数.npz` (`float64`), `对比图.png`, `参数.json`, and component previews.

---

## Visual Showcase

<p align="center">
  <img src="./assets/visual-showcase.png" alt="Weak-Light-Toolkit Spot Morphologies and Wavelet Decomposition Showcase" width="100%" />
</p>

- **Top row**: Six equal-flux synthetic spot morphologies rendered from `configs/spot_*.yaml` (`37×37` center crop, `inferno` colormap).
- **Bottom row**: Live output of `configs/sensor_noise_test.yaml` decomposed with 4-level B3 Starlet wavelets (`65×65` center crop), showing how fine noise and hot pixels isolate into `D1`/`D2` while the smooth gradient background collects in `C4`.

---

## Module 1: Synthetic Scene Generator

Every configuration outputs four `float32` arrays shaped `[1, H, W]` with the strict invariant **`clean == signal + background`**. Sensor noise modifies only `observed`, applied in fixed physical order:

```text
clean  →  PRNU  →  Poisson shot noise  →  Dark current  →  Hot pixels  →  Gaussian readout  →  observed
```

### Key Features

| Component | Options | Notes |
| :--- | :--- | :--- |
| **Spot Shapes** | `gaussian`, `flat_top`, `ring`, `double_lobe`, `comet`, `moffat` | Peak or total-flux normalization, sub-pixel `(x, y)` center, rotation angle |
| **Backgrounds** | `black`, `constant`, `gradient` | Horizontal or vertical linear gradient over `[0, 1]` |
| **Noise Streams** | PRNU, Poisson, Dark current, Hot pixels, Gaussian | Independent `RandomStream` IDs; exact reproducibility via `experiment.seed` |
| **Exports** | Standard `.npy` bundle · WeakLightLab `float32` TIFF | Includes binary peak masks (`1%` of peak), minimum bounding ROI JSON, and `metadata.json` |

### Preset Configs (`configs/`)

| Config | Purpose |
| :--- | :--- |
| [`single_target.yaml`](./configs/single_target.yaml) | Single Gaussian target on a black background |
| [`background_test.yaml`](./configs/background_test.yaml) | Linear gradient background verification |
| [`noise_test.yaml`](./configs/noise_test.yaml) | Gaussian readout noise only |
| [`sensor_noise_test.yaml`](./configs/sensor_noise_test.yaml) | All 5 sensor noise mechanisms combined |
| `spot_*.yaml` (6 files) | Equal-flux morphology comparison (`gaussian`, `flat_top`, `ring`, `double_lobe`, `comet`, `moffat`) |

<details>
<summary>More Scene Generator CLI Commands</summary>

```powershell
# Standard single-experiment export
python examples/generate_example.py configs/single_target.yaml

# Export multi-sample WeakLightLab dataset (float32 TIFF + masks + ROIs)
python examples/generate_example.py configs/single_target.yaml --dataset-name Demo_Dataset --sample-config configs/sensor_noise_test.yaml

# Isolated 5-mechanism sensor noise residual gallery
python examples/generate_noise_gallery.py

# Three-panel comparison (clean / ordinary noise / complex noise)
python examples/generate_three_noise_comparison.py

# Re-render README diagrams & visual showcase PNGs
python examples/render_readme_assets.py
```

</details>

See [`docs/config-reference.md`](./docs/config-reference.md) for the complete YAML schema, field constraints, and annotation rules.

---

## Module 2: Classical Image Decomposition

All 9 methods read grayscale inputs in **`float64`** (`0.299R + 0.587G + 0.114B`) and write results to fresh, timestamped directories under `outputs/` (override with `--output-dir`).

| Family | Method | Key Output / Role | Module Path |
| :--- | :--- | :--- | :--- |
| **Multiscale & Frequency** | **Starlet Wavelet** | Default 4-level B3 spline (`D1` weight 0.5); exact additive layers `D1..Dk`, `Ck` | `decomposition/wavelet/` |
| **Multiscale & Frequency** | **2D FFT / BEMD** | Spectral band split & bidimensional empirical mode components (`BIMF`) | `decomposition/freq_emd/` |
| **Matrix Factorization** | **SVD** | Rank-1 mode decomposition and partial reconstructions | `decomposition/svd/` |
| **Matrix Factorization** | **PCA** | Principal component modes and energy distribution | `decomposition/pca/` |
| **Matrix Factorization** | **LRSD (Stable PCP)** | Low-rank `L` + sparse `S` + residual `N` separation with Frobenius bound `--epsilon` | `decomposition/lrsd/` |
| **Tensor & Hankel** | **Patch Tensor** | Non-local similar-patch 3D tensor stacking and response | `decomposition/patch_tensor/` |
| **Tensor & Hankel** | **Hankel → SVD** | Sliding-window Hankel matrix lifting + SVD | `decomposition/hankel_lifting/` |
| **Tensor & Hankel** | **Hankel → Tucker** | 4th-order Tucker / HOSVD low-rank tensor approximation | `decomposition/hankel_tucker/` |
| **Tensor & Hankel** | **Hankel → CP** | 4th-order CP-ALS low-rank tensor approximation | `decomposition/hankel_cp/` |

<details>
<summary>CLI Cheat-Sheet (All 9 Decomposition Commands)</summary>

```powershell
# Multiscale & Frequency
python decomposition/wavelet/main.py samples/complex_noise.png
python decomposition/freq_emd/main.py samples/complex_noise.png --emd-max-side 64 --no-show

# Matrix Factorization
python decomposition/svd/svd_decomposition.py samples/complex_noise.png --no-show
python decomposition/pca/pca_decomposition.py samples/complex_noise.png --no-show
python decomposition/lrsd/main.py samples/complex_noise.png --epsilon 1000 --max-side 32

# Tensor & Hankel Lifting
python decomposition/patch_tensor/patch_tensor.py samples/complex_noise.png --stride 4 --no-show
python decomposition/hankel_lifting/hankel_lifting.py samples/complex_noise.png --stride 4 --no-show
python decomposition/hankel_tucker/hankel_tucker.py samples/ordinary_noise.png --no-show
python decomposition/hankel_cp/hankel_cp.py samples/ordinary_noise.png --no-show
```

Append `--help` to any command to inspect all flags. Synthetic demo images (`clean.png`, `ordinary_noise.png`, `complex_noise.png`) are included in `samples/`.

</details>

---

## Repository Structure

```text
Weak-Light-Toolkit/
├── assets/                   # Bilingual architecture & live visual showcase PNGs
├── scene_generator/          # YAML loader, kernels, backgrounds, noise streams, exporters
├── decomposition/            # 9 classical decomposition methods + shared io_utils.py
├── configs/                  # 10 runnable YAML scene configurations
├── examples/                 # End-to-end demo, galleries, and README asset renderer
├── samples/                  # Synthetic grayscale demo images
├── docs/                     # Complete YAML schema & annotation reference
├── tests/                    # Annotation, math invariant, and CLI isolation tests
├── outputs/                  # Generated outputs (ignored by Git)
├── requirements.txt          # Unified Python dependencies
├── AGENTS.md                 # Engineering invariants & contribution rules
├── README.md                 # English landing page
└── README.zh-CN.md           # Simplified Chinese landing page
```

---

## Verification

Run the full check suite from the repository root before submitting changes:

```powershell
python -m compileall -q scene_generator decomposition examples tests
python -m unittest discover -s tests -v
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml --output-dir outputs/_smoke_test
```

Engineering invariants and dataset compatibility rules are documented in [`AGENTS.md`](./AGENTS.md).
