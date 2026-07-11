"""platform_config.py — PATH_PORTABILITY_ONLY execution roots.

Configures CODE_ROOT, DATASET_ROOT, MANIFEST_DIR, MODEL_OUTPUT_BASE for
Kaggle, Colab, or local runs. Does not alter scientific training logic.
"""

from __future__ import annotations

import importlib
import os
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

CANONICAL_RUN_ID = "v3_1_1_20260626T064606Z"
MANIFEST_FILES = (
    "train_manifest.csv",
    "val_manifest.csv",
    "test_manifest.csv",
    "class_mapping.json",
)


def detect_execution_platform() -> str:
    """Return 'kaggle', 'colab', or 'local'."""
    if Path("/kaggle/input").exists():
        return "kaggle"
    try:
        import google.colab  # noqa: F401, PLC0415

        return "colab"
    except ImportError:
        return "local"


def mount_colab_drive_if_needed(platform: str) -> None:
    """Mount Google Drive only when platform is Colab."""
    if platform != "colab":
        print(f"Platform={platform!r} — skipping Colab Drive mount")
        return
    from google.colab import drive  # noqa: PLC0415

    drive.mount("/content/drive")
    print("Drive mounted")


def configure_paths(
    model_artifact_subdir: str,
    execution_platform: Optional[str] = None,
    code_root: Optional[Path] = None,
    dataset_root: Optional[Path] = None,
    manifest_dir: Optional[Path] = None,
    model_output_base: Optional[Path] = None,
    kaggle_dataset_slug: Optional[str] = None,
) -> Dict[str, Path]:
    """Resolve filesystem roots for the current platform.

    Operator overrides: pass explicit Path values for any root.
    On Kaggle, set ``kaggle_dataset_slug`` when images are attached as
    ``/kaggle/input/<slug>/`` with manifest ``relative_path`` values relative
    to that root (e.g. ``train/Tomato___Bacterial_spot/...``).
    """
    platform = execution_platform or detect_execution_platform()

    if code_root is None:
        if platform == "kaggle":
            default = Path("/kaggle/working/Tomato_Leaf_Disease_Classification")
            code_root = default if default.parent.exists() else Path("/kaggle/working")
        elif platform == "colab":
            code_root = Path("/content/drive/MyDrive/Tomato_Leaf_Disease_Classification")
        else:
            code_root = Path.cwd()

    if manifest_dir is None:
        manifest_dir = (
            code_root
            / "colab_artifacts/eda_runs"
            / CANONICAL_RUN_ID
            / "manifests"
        )

    if dataset_root is None:
        if platform == "kaggle" and kaggle_dataset_slug:
            dataset_root = Path("/kaggle/input") / kaggle_dataset_slug
        else:
            dataset_root = code_root / "raw_dataset" / "tomato"

    if model_output_base is None:
        model_output_base = code_root / "colab_artifacts" / model_artifact_subdir

    model_output_base.mkdir(parents=True, exist_ok=True)

    return {
        "EXECUTION_PLATFORM": platform,
        "CODE_ROOT": Path(code_root),
        "MANIFEST_DIR": Path(manifest_dir),
        "DATASET_ROOT": Path(dataset_root),
        "MODEL_OUTPUT_BASE": Path(model_output_base),
        "CANONICAL_RUN_ID": CANONICAL_RUN_ID,
    }


def validate_paths(paths: Dict[str, Path]) -> None:
    """Fail fast if required roots or manifest files are missing."""
    errors: List[str] = []
    for key in ("CODE_ROOT", "DATASET_ROOT", "MANIFEST_DIR", "MODEL_OUTPUT_BASE"):
        p = paths[key]
        if not p.exists():
            errors.append(f"MISSING: {key} = {p}")

    for fname in MANIFEST_FILES:
        fpath = paths["MANIFEST_DIR"] / fname
        if not fpath.exists():
            errors.append(f"MISSING manifest: {fpath}")

    src_marker = paths["CODE_ROOT"] / "src" / "data_pipeline.py"
    if not src_marker.exists():
        errors.append(f"MISSING src marker: {src_marker}")

    if errors:
        raise RuntimeError("Path validation FAILED:\n" + "\n".join(f"  {e}" for e in errors))

    print("[platform_config] Path validation PASSED")


def spot_check_manifest_paths(manifest_dir: Path, dataset_root: Path, n_per_split: int = 3) -> None:
    """Resolve sample manifest rows under DATASET_ROOT."""
    from src.data_pipeline import load_manifest  # noqa: PLC0415

    for split in ("train", "val", "test"):
        rows = load_manifest(manifest_dir, split)
        for row in rows[:n_per_split]:
            fpath = dataset_root / row["relative_path"]
            if not fpath.exists():
                raise FileNotFoundError(
                    f"Manifest path not found ({split}): {fpath}\n"
                    f"  relative_path={row['relative_path']!r}\n"
                    f"  DATASET_ROOT={dataset_root}"
                )
    print(
        f"[platform_config] Spot-check PASSED: {n_per_split} paths/split under {dataset_root}"
    )


def test_output_writable(model_output_base: Path) -> None:
    """K4 — write/read/delete probe under MODEL_OUTPUT_BASE."""
    model_output_base.mkdir(parents=True, exist_ok=True)
    probe = model_output_base / ".write_probe_cv3c"
    payload = b"cv3c-writable-probe"
    probe.write_bytes(payload)
    if probe.read_bytes() != payload:
        raise RuntimeError(f"Write probe readback failed: {probe}")
    probe.unlink()
    print(f"[platform_config] Output writable: {model_output_base}")


def print_import_provenance() -> None:
    """Print resolved file paths for critical src modules."""
    modules = (
        "src.data_pipeline",
        "src.model_builders",
        "src.training_utils",
        "src.evaluation_utils",
        "src.artifact_utils",
        "src.reproducibility",
        "src.platform_config",
    )
    print("[platform_config] Import provenance:")
    for name in modules:
        mod = importlib.import_module(name)
        print(f"  {name}: {getattr(mod, '__file__', '?')}")
