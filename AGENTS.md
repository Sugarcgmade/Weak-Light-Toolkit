# Weak-Light-Toolkit Rules

## Scope & Public Boundary

- This repository is the **public** weak-light infrastructure toolkit combining:
  - `scene_generator/` — deterministic YAML-driven synthetic scene & sensor noise generator.
  - `decomposition/` — classical image decomposition methods (wavelet, SVD, PCA, LRSD, FFT/BEMD, patch tensor, Hankel lifting/Tucker/CP).
- Keep private detection algorithms, experimental logs, personal paths, credentials, and unpublished real-camera captures out of this repository.

## Scene Generator Invariants (`scene_generator/`)

- All generated arrays are `float32` with shape `[T, H, W]` (currently `T = 1`).
- Always preserve `clean == signal + background`. Sensor noise mechanisms modify only `observed`.
- `experiment.seed` is the sole user-facing master seed. Each noise mechanism uses its registered integer `RandomStream` via `rng.make_rng`; never share mutable RNGs or reorder/reuse stream IDs.
- Keep `docs/config-reference.md` aligned with `scene_generator/config.py`.
- Preserve internal dataset export filenames (`数组/`, `标注/`, `T_光斑真值.tif`, `D_混合图像.tif`, etc.) unless breaking downstream compatibility is explicitly approved.

## Decomposition Invariants (`decomposition/`)

- Keep each method's mathematical implementation independent; share only lightweight I/O helpers (`decomposition/io_utils.py`, `decomposition/hankel_lifting/tensor_lifting.py`).
- Compute in `float64` grayscale (`0.299R + 0.587G + 0.114B`). Coordinates are 0-based `(row, col)`.
- Always write outputs into fresh unique run directories under `outputs/` (ignored by Git); never overwrite prior results.
- Store numeric truth in `.npy`/`.npz`; treat `.png` strictly as previews.

## Verification

Run from the repository root before committing:

```powershell
python -m compileall -q scene_generator decomposition examples tests
python -m unittest discover -s tests -v
python examples/generate_and_decompose.py configs/sensor_noise_test.yaml --output-dir outputs/_smoke_test
```

Remove `outputs/_smoke_test` after confirming the smoke test passes.
