"""End-to-end demo: generate a synthetic weak-light scene and decompose it with Starlet wavelets."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from decomposition.io_utils import save as save_decomposition  # noqa: E402
from decomposition.wavelet.main import decompose as wavelet_decompose  # noqa: E402
from scene_generator import generate_scene, load_config, save_experiment  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "config",
        nargs="?",
        type=Path,
        default=Path("configs/sensor_noise_test.yaml"),
        help="Path to scene YAML configuration (default: configs/sensor_noise_test.yaml)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/pipeline_demo"),
        help="Base directory for generated scene and decomposition results",
    )
    parser.add_argument("--order", type=int, choices=[1, 3, 5, 7, 9], default=3, help="B-spline wavelet order")
    parser.add_argument("--levels", type=int, default=4, help="Number of wavelet decomposition levels (1-10)")
    parser.add_argument("--d1-weight", type=float, default=0.5, help="Weight applied to D1 detail layer on reconstruction")
    args = parser.parse_args()

    if not np.isfinite(args.d1_weight):
        parser.error("--d1-weight must be finite")

    config = load_config(args.config)
    arrays = generate_scene(config)
    assert np.array_equal(arrays["clean"], arrays["signal"] + arrays["background"])

    scene_dir = save_experiment(config, arrays, args.output_dir / "scene")
    observed = arrays["observed"][0].astype(np.float64)
    parts = wavelet_decompose(observed, order=args.order, levels=args.levels)
    np.testing.assert_allclose(sum(parts.values()), observed, atol=1e-10, rtol=1e-12)

    reconstructed = sum(parts.values()) + (args.d1_weight - 1.0) * parts["D1"]
    wavelet_dir = save_decomposition(
        scene_dir / "数组" / "observed.npy",
        args.output_dir / "wavelet",
        observed,
        parts,
        reconstructed,
        {
            "config": str(args.config),
            "order": args.order,
            "levels": args.levels,
            "d1_weight": args.d1_weight,
            "other_weights": 1,
            "boundary": "reflect",
        },
    )

    recon_err = float(np.max(np.abs(sum(parts.values()) - observed)))
    print(f"scene_dir: {scene_dir.resolve()}")
    print(f"wavelet_dir: {wavelet_dir.resolve()}")
    print(f"shape: {observed.shape}, max_additive_error: {recon_err:.3e}")
    print("pipeline_demo: PASS")


if __name__ == "__main__":
    main()
