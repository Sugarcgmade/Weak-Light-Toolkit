"""Render bilingual architecture diagrams and live visual showcase PNGs for README pages."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from decomposition.wavelet.main import decompose as wavelet_decompose  # noqa: E402
from scene_generator import generate_scene, load_config  # noqa: E402

ASSETS_DIR = ROOT / "assets"

# Shared academic palette matching Sugarcgmade/Skills visual system
BG_OUTER = "#F8FAFC"
SURFACE = "#FFFFFF"
PANEL_BG = "#F1F5F9"
NAVY = "#1B4F72"
NAVY_SOFT = "#EBF3F9"
TEAL = "#0F766E"
TEAL_SOFT = "#E6F4F1"
AMBER = "#B45309"
AMBER_SOFT = "#FEF3C7"
BORDER = "#CBD5E1"
BORDER_LIGHT = "#E2E8F0"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
TEXT_LIGHT = "#64748B"


def _set_font(lang: str) -> None:
    if lang == "zh":
        plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def _rounded_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str = SURFACE,
    ec: str = BORDER,
    lw: float = 1.1,
    r: float = 0.015,
    zorder: int = 2,
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _pill(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    fc: str,
    ec: str,
    tc: str,
    fontsize: float = 8.6,
    weight: str = "bold",
    zorder: int = 4,
) -> None:
    _rounded_box(ax, x, y, w, h, fc=fc, ec=ec, lw=1.0, r=h / 2.0, zorder=zorder)
    ax.text(
        x + w / 2.0,
        y + h / 2.0,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight=weight,
        color=tc,
        zorder=zorder + 1,
    )


def _arrow(
    ax: plt.Axes,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    color: str = NAVY,
    lw: float = 1.8,
) -> None:
    arr = FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        arrowstyle="-|>,head_length=5.5,head_width=3.6",
        color=color,
        linewidth=lw,
        mutation_scale=1.0,
        zorder=5,
    )
    ax.add_patch(arr)


def render_architecture(lang: str) -> Path:
    _set_font(lang)
    is_zh = lang == "zh"

    fig = plt.figure(figsize=(12.0, 6.13), dpi=150, facecolor=BG_OUTER)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=BG_OUTER)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Outer subtle frame
    _rounded_box(ax, 0.012, 0.018, 0.976, 0.964, fc=SURFACE, ec=BORDER_LIGHT, lw=1.2, r=0.022, zorder=0)

    # Top accent bar
    _rounded_box(ax, 0.032, 0.914, 0.008, 0.044, fc=NAVY, ec="none", lw=0, r=0.004, zorder=2)

    # Header text
    ax.text(
        0.048,
        0.941,
        "Weak-Light-Toolkit",
        fontsize=20,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
        zorder=3,
    )
    subtitle = (
        "开源弱光仿真与经典图像分解双模块架构 · 确定性场景生成 → 9 种矩阵 / 变换 / 张量分解"
        if is_zh
        else "Dual-Module Weak-Light Infrastructure · Deterministic Scene Generation → 9 Classical Decomposers"
    )
    ax.text(0.048, 0.903, subtitle, fontsize=10.2, color=TEXT_MUTED, va="center", zorder=3)

    # Header pills
    if is_zh:
        pills = [
            (0.675, 0.095, "float32 / float64", NAVY_SOFT, "#BFD6E8", NAVY),
            (0.779, 0.092, "5 独立噪声流", TEAL_SOFT, "#B4DFD8", TEAL),
            (0.880, 0.088, "9 种分解方法", AMBER_SOFT, "#F4D19B", AMBER),
        ]
    else:
        pills = [
            (0.665, 0.105, "float32 / float64", NAVY_SOFT, "#BFD6E8", NAVY),
            (0.779, 0.098, "5 Noise Streams", TEAL_SOFT, "#B4DFD8", TEAL),
            (0.886, 0.082, "9 Decomposers", AMBER_SOFT, "#F4D19B", AMBER),
        ]
    for px, pw, label, fc, ec, tc in pills:
        _pill(ax, px, 0.916, pw, 0.040, label, fc=fc, ec=ec, tc=tc, fontsize=8.3)

    # ================= MODULE 1 =================
    _rounded_box(ax, 0.032, 0.565, 0.936, 0.305, fc=PANEL_BG, ec="#C5D5E4", lw=1.3, r=0.018, zorder=1)
    _pill(
        ax,
        0.048,
        0.818,
        0.098 if is_zh else 0.105,
        0.036,
        "模块一 · 生成" if is_zh else "MODULE 1",
        fc=NAVY,
        ec="none",
        tc="#FFFFFF",
        fontsize=8.6,
    )
    ax.text(
        0.163 if is_zh else 0.168,
        0.836,
        "弱光合成场景生成器（scene_generator/）" if is_zh else "Synthetic Scene Generator  (scene_generator/)",
        fontsize=11.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
        zorder=3,
    )
    ax.text(
        0.950,
        0.836,
        "单帧 [1, H, W] · clean == signal + background" if is_zh else "Shape [1, H, W]  ·  clean == signal + background",
        fontsize=8.4,
        color=TEXT_LIGHT,
        ha="right",
        va="center",
        zorder=3,
    )

    m1_cards = (
        [
            ("1. YAML 配置解析", "configs/*.yaml", ["• 字段与数值边界校验", "• 唯一主种子 experiment.seed", "• 内置 10 份可运行配置"]),
            ("2. 信号与背景合成", "Signal + Bg", ["• 6 种光斑：Gaussian / Ring 等", "• 3 种背景：黑场 / 常数 / 渐变", "• 保持 float32 连续真值"]),
            ("3. 五噪声独立流", "Noise Chain", ["• PRNU → 光子泊松 → 暗电流", "• 热像素 → 高斯读出噪声", "• 开关单机制不扰动其余场"]),
            ("4. 可复现数据导出", "outputs/scene/", ["• .npy / float32 TIFF 真值", "• 二值掩膜与矩形标注 JSON", "• metadata.json 完整溯源"]),
        ]
        if is_zh
        else [
            ("1. YAML Configs", "configs/*.yaml", ["• Strict schema validation", "• Sole seed: experiment.seed", "• 10 runnable example configs"]),
            ("2. Signal & Bg", "clean = S + B", ["• 6 spots: Gaussian, Ring, etc.", "• 3 bgs: black, const, gradient", "• Exact float32 truth arrays"]),
            ("3. Noise Streams", "5 Mechanisms", ["• PRNU → Poisson → Dark", "• Hot pixels → Gaussian readout", "• Isolated RNG per mechanism"]),
            ("4. Export Bundle", "outputs/scene/", ["• .npy & float32 TIFF truth", "• Peak masks & ROI JSON", "• metadata.json provenance"]),
        ]
    )

    cw1 = 0.206
    gap1 = 0.024
    x_start = 0.050
    for i, (title, badge, bullets) in enumerate(m1_cards):
        cx = x_start + i * (cw1 + gap1)
        _rounded_box(ax, cx, 0.598, cw1, 0.202, fc=SURFACE, ec=BORDER, lw=1.0, r=0.013, zorder=2)
        ax.text(cx + 0.012, 0.768, title, fontsize=9.5, fontweight="bold", color=TEXT_DARK, va="center", zorder=3)
        _pill(ax, cx + cw1 - 0.085, 0.753, 0.074, 0.029, badge, fc=NAVY_SOFT, ec="#CBDDE9", tc=NAVY, fontsize=6.5, weight="semibold")
        ax.plot([cx + 0.012, cx + cw1 - 0.012], [0.738, 0.738], color=BORDER_LIGHT, lw=0.9, zorder=3)
        for j, line in enumerate(bullets):
            ax.text(cx + 0.012, 0.703 - j * 0.038, line, fontsize=8.0, color=TEXT_MUTED, va="center", zorder=3)
        if i < len(m1_cards) - 1:
            _arrow(ax, cx + cw1 + 0.004, 0.699, cx + cw1 + gap1 - 0.004, 0.699, color=NAVY, lw=1.7)

    # Connector bridge between Module 1 and Module 2 (pill sits cleanly between two short lines/arrows)
    ax.plot([0.500, 0.500], [0.566, 0.551], color=TEAL, lw=2.0, zorder=2)
    _pill(
        ax,
        0.340,
        0.517,
        0.320,
        0.035,
        "观测帧 observed  [1, H, W]  float32 → float64" if is_zh else "Observed Frame  [1, H, W]  float32 → float64",
        fc=TEAL_SOFT,
        ec="#99D1C9",
        tc=TEAL,
        fontsize=8.2,
    )
    _arrow(ax, 0.500, 0.517, 0.500, 0.499, color=TEAL, lw=2.0)

    # ================= MODULE 2 =================
    _rounded_box(ax, 0.032, 0.186, 0.936, 0.312, fc=PANEL_BG, ec="#C2DDD8", lw=1.3, r=0.018, zorder=1)
    _pill(
        ax,
        0.048,
        0.448,
        0.098 if is_zh else 0.105,
        0.036,
        "模块二 · 分解" if is_zh else "MODULE 2",
        fc=TEAL,
        ec="none",
        tc="#FFFFFF",
        fontsize=8.6,
    )
    ax.text(
        0.163 if is_zh else 0.168,
        0.466,
        "经典图像分解算法库（decomposition/）" if is_zh else "Classical Image Decomposition Library  (decomposition/)",
        fontsize=11.8,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
        zorder=3,
    )
    ax.text(
        0.950,
        0.466,
        "float64 灰度计算 · 每次运行独立目录" if is_zh else "float64 grayscale  ·  Unique run directories",
        fontsize=8.4,
        color=TEXT_LIGHT,
        ha="right",
        va="center",
        zorder=3,
    )

    m2_cards = (
        [
            (
                "多尺度与频域分解",
                "2 种方法",
                TEAL,
                TEAL_SOFT,
                [
                    "• Starlet 小波（wavelet/）：B1–B9 核、1–10 层",
                    "• 默认 4 层 B3 样条，D1 权重可调",
                    "• 2D FFT / BEMD（freq_emd/）：频带与经验模态",
                ],
                "输出：D1..Dk / Ck 系数 · FFT / BIMF 分量",
            ),
            (
                "矩阵低秩与主成分分解",
                "3 种方法",
                NAVY,
                NAVY_SOFT,
                [
                    "• SVD（svd/）：秩一分量分解与重构",
                    "• PCA（pca/）：主成分模式提取与投影",
                    "• LRSD / Stable PCP（lrsd/）：L + S + N 分离",
                ],
                "输出：实际系数 .npz · 模态能量与重构图",
            ),
            (
                "张量与 Hankel 提升分解",
                "4 种方法",
                AMBER,
                AMBER_SOFT,
                [
                    "• Patch Tensor（patch_tensor/）：相似块三阶张量",
                    "• Hankel → SVD（hankel_lifting/）：滑窗升维",
                    "• Hankel → Tucker (HOSVD)  &  CP (ALS)",
                ],
                "输出：ppt_overview.png · feature_score.npy",
            ),
        ]
        if is_zh
        else [
            (
                "Multiscale & Frequency",
                "2 Methods",
                TEAL,
                TEAL_SOFT,
                [
                    "• Starlet Wavelet (wavelet/): B1–B9, 1–10 levels",
                    "• Default 4-level B3 spline, tunable D1 weight",
                    "• 2D FFT & BEMD (freq_emd/): spectral & BIMF",
                ],
                "Outputs: D1..Dk / Ck coeffs · FFT / BIMF layers",
            ),
            (
                "Matrix Factorization",
                "3 Methods",
                NAVY,
                NAVY_SOFT,
                [
                    "• SVD (svd/): rank-1 mode decomposition",
                    "• PCA (pca/): principal component projection",
                    "• LRSD / Stable PCP (lrsd/): L + S + N split",
                ],
                "Outputs: .npz arrays · energy & reconstructions",
            ),
            (
                "Tensor & Hankel Lifting",
                "4 Methods",
                AMBER,
                AMBER_SOFT,
                [
                    "• Patch Tensor (patch_tensor/): 3D patch stack",
                    "• Hankel → SVD (hankel_lifting/): matrix lifting",
                    "• Hankel → Tucker (HOSVD)  &  CP (ALS)",
                ],
                "Outputs: ppt_overview.png · feature_score.npy",
            ),
        ]
    )

    cw2 = 0.285
    gap2 = 0.0225
    x2_start = 0.050
    for i, (title, badge, accent, soft, bullets, footer) in enumerate(m2_cards):
        cx = x2_start + i * (cw2 + gap2)
        _rounded_box(ax, cx, 0.208, cw2, 0.220, fc=SURFACE, ec=BORDER, lw=1.0, r=0.013, zorder=2)
        # Top colored thin strip
        _rounded_box(ax, cx + 0.012, 0.415, cw2 - 0.024, 0.006, fc=accent, ec="none", lw=0, r=0.003, zorder=3)
        ax.text(cx + 0.014, 0.388, title, fontsize=10.1, fontweight="bold", color=TEXT_DARK, va="center", zorder=3)
        _pill(ax, cx + cw2 - 0.078, 0.374, 0.066, 0.028, badge, fc=soft, ec=BORDER_LIGHT, tc=accent, fontsize=7.1)
        ax.plot([cx + 0.012, cx + cw2 - 0.012], [0.363, 0.363], color=BORDER_LIGHT, lw=0.8, zorder=3)
        for j, line in enumerate(bullets):
            ax.text(cx + 0.014, 0.336 - j * 0.032, line, fontsize=7.9, color=TEXT_MUTED, va="center", zorder=3)
        _rounded_box(ax, cx + 0.012, 0.218, cw2 - 0.024, 0.033, fc=soft, ec="none", lw=0, r=0.007, zorder=3)
        ax.text(cx + 0.021, 0.2345, footer, fontsize=7.4, color=accent, fontweight="semibold", va="center", zorder=4)

    # ================= BOTTOM INVARIANT CARDS =================
    bottom_cards = (
        [
            ("独立随机流（Determinism）", "experiment.seed 派生永久编号的 RandomStream；\n可精确复现，开关单机制不扰动其余随机场。"),
            ("数值真值优先（Numeric-First）", ".npy / .npz 保存未裁剪浮点真值数据，\n.png 严格仅作预览，避免独立归一化误差。"),
            ("开箱即用与回归保障（21 Tests）", "仓库根目录直接运行，无需手设 PYTHONPATH；\n覆盖标注校验、数学不变量与 CLI 隔离测试。"),
        ]
        if is_zh
        else [
            ("Isolated Random Streams", "experiment.seed drives permanent RandomStream IDs\nfor exact, reproducible single-mechanism ablation."),
            ("Numeric-First Contract", ".npy / .npz store unclipped float truth arrays;\n.png outputs are strictly visual previews."),
            ("Zero-Config CLI & 21 Tests", "Runs straight from repo root with no PYTHONPATH;\ncovers annotations, math invariants & CLI isolation."),
        ]
    )

    bw = 0.298
    bgap = 0.021
    for i, (title, body) in enumerate(bottom_cards):
        bx = 0.032 + i * (bw + bgap)
        _rounded_box(ax, bx, 0.048, bw, 0.112, fc="#F8FAFC", ec=BORDER, lw=0.95, r=0.012, zorder=1)
        ax.text(bx + 0.014, 0.132, title, fontsize=9.1, fontweight="bold", color=NAVY, va="center", zorder=3)
        ax.text(bx + 0.014, 0.084, body, fontsize=7.7, color=TEXT_MUTED, va="center", linespacing=1.45, zorder=3)

    out_path = ASSETS_DIR / ("architecture.zh-CN.png" if is_zh else "architecture.png")
    fig.savefig(out_path, dpi=150, facecolor=BG_OUTER)
    plt.close(fig)
    return out_path


def _crop_center(arr: np.ndarray, cy: int, cx: int, half: int) -> np.ndarray:
    return arr[cy - half : cy + half + 1, cx - half : cx + half + 1]


def render_showcase(lang: str) -> Path:
    _set_font(lang)
    is_zh = lang == "zh"

    spot_specs = [
        ("spot_gaussian.yaml", "高斯核 Gaussian" if is_zh else "Gaussian"),
        ("spot_flat_top.yaml", "平顶椭圆 Flat-top" if is_zh else "Flat-top"),
        ("spot_ring.yaml", "空心环 Ring" if is_zh else "Ring"),
        ("spot_double_lobe.yaml", "对称双瓣 Double-lobe" if is_zh else "Double-lobe"),
        ("spot_comet.yaml", "单侧拖尾 Comet" if is_zh else "Comet"),
        ("spot_moffat.yaml", "Moffat 长翼" if is_zh else "Moffat"),
    ]
    spot_images = []
    for cfg_name, label in spot_specs:
        cfg = load_config(ROOT / "configs" / cfg_name)
        data = generate_scene(cfg)
        sig = data["signal"][0].astype(np.float64)
        crop = _crop_center(sig, 32, 32, 18)
        spot_images.append((label, crop))

    # Row 2: Live end-to-end sensor_noise_test -> Starlet wavelet decomposition
    noise_cfg = load_config(ROOT / "configs" / "sensor_noise_test.yaml")
    noise_data = generate_scene(noise_cfg)
    sig_full = noise_data["signal"][0].astype(np.float64)
    obs_full = noise_data["observed"][0].astype(np.float64)
    parts = wavelet_decompose(obs_full, order=3, levels=4)
    recon_full = sum(parts.values()) - 0.5 * parts["D1"]

    half = 32
    cy, cx = 128, 128
    row2_specs = [
        ("Signal 真值" if is_zh else "Signal (Truth)", _crop_center(sig_full, cy, cx, half), "gray", False),
        ("Observed 五噪声" if is_zh else "Observed (5 Noises)", _crop_center(obs_full, cy, cx, half), "gray", False),
        ("Starlet D1 细噪声" if is_zh else "Wavelet D1 (Noise)", _crop_center(parts["D1"], cy, cx, half), "coolwarm", True),
        ("Starlet D2 细节" if is_zh else "Wavelet D2 (Detail)", _crop_center(parts["D2"], cy, cx, half), "coolwarm", True),
        ("Starlet C4 平滑背景" if is_zh else "Wavelet C4 (Bg)", _crop_center(parts["C4"], cy, cx, half), "gray", False),
        ("重构 (0.5×D1)" if is_zh else "Reconstructed (0.5×D1)", _crop_center(recon_full, cy, cx, half), "gray", False),
    ]

    fig = plt.figure(figsize=(12.0, 5.45), dpi=150, facecolor=BG_OUTER)
    bg_ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=BG_OUTER)
    bg_ax.set_xlim(0.0, 1.0)
    bg_ax.set_ylim(0.0, 1.0)
    bg_ax.axis("off")

    _rounded_box(bg_ax, 0.012, 0.018, 0.976, 0.964, fc=SURFACE, ec=BORDER_LIGHT, lw=1.2, r=0.022, zorder=0)

    # Row 1 container
    _rounded_box(bg_ax, 0.032, 0.515, 0.936, 0.435, fc=PANEL_BG, ec="#C5D5E4", lw=1.1, r=0.016, zorder=1)
    _pill(bg_ax, 0.048, 0.900, 0.072, 0.033, "ROW 1", fc=NAVY, ec="none", tc="#FFFFFF", fontsize=7.8)
    bg_ax.text(
        0.132,
        0.917,
        "等通量六形态合成光斑（configs/spot_*.yaml · 中心 37×37 裁剪，inferno 伪彩）"
        if is_zh
        else "Equal-Flux Spot Morphologies  (configs/spot_*.yaml · 37×37 Center Crop, inferno)",
        fontsize=10.6,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
        zorder=3,
    )

    # Row 2 container
    _rounded_box(bg_ax, 0.032, 0.048, 0.936, 0.435, fc=PANEL_BG, ec="#C2DDD8", lw=1.1, r=0.016, zorder=1)
    _pill(bg_ax, 0.048, 0.433, 0.072, 0.033, "ROW 2", fc=TEAL, ec="none", tc="#FFFFFF", fontsize=7.8)
    bg_ax.text(
        0.132,
        0.450,
        "端到端实跑演示：五噪声弱光场景 → Starlet 4 层 B3 小波分解（中心 65×65 裁剪）"
        if is_zh
        else "Live End-to-End Demo: 5-Noise Scene → 4-Level B3 Starlet Wavelet  (65×65 Center Crop)",
        fontsize=10.6,
        fontweight="bold",
        color=TEXT_DARK,
        va="center",
        zorder=3,
    )

    n = 6
    left = 0.048
    right = 0.952
    total_w = right - left
    gap = 0.014
    pw = (total_w - gap * (n - 1)) / n

    # Plot row 1
    for i, (label, img) in enumerate(spot_images):
        px = left + i * (pw + gap)
        im_ax = fig.add_axes([px, 0.548, pw, 0.312])
        im_ax.imshow(img, cmap="inferno", interpolation="nearest", vmin=0.0, vmax=float(img.max()))
        im_ax.set_xticks([])
        im_ax.set_yticks([])
        for spine in im_ax.spines.values():
            spine.set_edgecolor(BORDER)
            spine.set_linewidth(0.9)
        im_ax.set_title(label, fontsize=8.8, fontweight="bold", color=TEXT_DARK, pad=6)

    # Plot row 2
    obs_lo, obs_hi = float(np.percentile(obs_full, 1.0)), float(np.percentile(obs_full, 99.8))
    d1_crop = _crop_center(parts["D1"], cy, cx, half)
    d2_crop = _crop_center(parts["D2"], cy, cx, half)
    d_lim = max(float(np.percentile(np.abs(d1_crop), 99.2)), float(np.percentile(np.abs(d2_crop), 99.2)), 1e-6)
    for i, (label, img, cmap, sym) in enumerate(row2_specs):
        px = left + i * (pw + gap)
        im_ax = fig.add_axes([px, 0.080, pw, 0.312])
        if sym:
            im_ax.imshow(img, cmap=cmap, interpolation="nearest", vmin=-d_lim, vmax=d_lim)
        elif i == 0:
            im_ax.imshow(img, cmap=cmap, interpolation="nearest", vmin=0.0, vmax=float(img.max()))
        else:
            im_ax.imshow(img, cmap=cmap, interpolation="nearest", vmin=obs_lo, vmax=obs_hi)
        im_ax.set_xticks([])
        im_ax.set_yticks([])
        for spine in im_ax.spines.values():
            spine.set_edgecolor(BORDER)
            spine.set_linewidth(0.9)
        im_ax.set_title(label, fontsize=8.6, fontweight="bold", color=TEXT_DARK, pad=6)

    out_path = ASSETS_DIR / ("visual-showcase.zh-CN.png" if is_zh else "visual-showcase.png")
    fig.savefig(out_path, dpi=150, facecolor=BG_OUTER)
    plt.close(fig)
    return out_path


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = [
        render_architecture("en"),
        render_architecture("zh"),
        render_showcase("en"),
        render_showcase("zh"),
    ]
    for path in outputs:
        print(f"wrote: {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
