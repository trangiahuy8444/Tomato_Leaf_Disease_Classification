"""artifact_utils.py — Run metadata, checksums, and artifact verification.

Manages the lifecycle of a training run's artifacts:
- Creating and updating run_metadata.json
- Computing SHA256 checksums for all output files
- Final artifact verification
- Model size recording

KHÔNG import TensorFlow ở module level.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Run metadata
# ---------------------------------------------------------------------------

def create_run_metadata(
    run_id: str,
    model_name: str,
    seed: int,
    run_mode: str,
    canonical_run_id: str,
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """Create initial run_metadata dict (status: running)."""
    return {
        "run_id": run_id,
        "model_name": model_name,
        "seed": seed,
        "run_mode": run_mode,
        "canonical_eda_run_id": canonical_run_id,
        "status": "running",
        "started_at_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "completed_at_utc": None,
        "failed_at_utc": None,
        "error": None,
        "not_for_reporting": run_mode == "smoke",
        "config": config,
    }


def mark_run_completed(metadata: Dict[str, Any], run_dir: Path) -> None:
    """Update status to completed and write to run_metadata.json."""
    metadata["status"] = "completed"
    metadata["completed_at_utc"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    _write_metadata(metadata, run_dir)


def mark_run_failed(metadata: Dict[str, Any], run_dir: Path, error: str) -> None:
    """Update status to failed and write to run_metadata.json."""
    metadata["status"] = "failed"
    metadata["failed_at_utc"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    metadata["error"] = error
    _write_metadata(metadata, run_dir)


def write_metadata(metadata: Dict[str, Any], run_dir: Path) -> None:
    """Write metadata dict to run_metadata.json in run_dir."""
    path = Path(run_dir) / "run_metadata.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


# Backward-compat alias
_write_metadata = write_metadata


# ---------------------------------------------------------------------------
# Checksums
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    """Compute SHA256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


CHECKSUM_EXCLUDE_NAMES = {
    "artifact_checksums.json",
    "run_metadata.json",
}


def compute_artifact_checksums(run_dir: Path) -> Dict[str, str]:
    """Compute SHA256 for all files in run_dir (recursively), excluding metadata files."""
    run_dir = Path(run_dir)
    checksums: Dict[str, str] = {}
    for fpath in sorted(run_dir.rglob("*")):
        if not fpath.is_file():
            continue
        if fpath.name in CHECKSUM_EXCLUDE_NAMES:
            continue
        rel = str(fpath.relative_to(run_dir))
        checksums[rel] = sha256_file(fpath)
    return checksums


def save_artifact_checksums(run_dir: Path) -> None:
    """Compute and save artifact_checksums.json in run_dir."""
    checksums = compute_artifact_checksums(run_dir)
    output_path = Path(run_dir) / "artifact_checksums.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(checksums, f, ensure_ascii=False, indent=2)
    print(f"[artifact_utils] Checksums saved: {len(checksums)} files → {output_path}")


# ---------------------------------------------------------------------------
# Model size
# ---------------------------------------------------------------------------

def get_checkpoint_size(checkpoint_dir: Path) -> Dict[str, Any]:
    """Return total size in bytes and MB of all files in the checkpoint directory."""
    checkpoint_dir = Path(checkpoint_dir)
    total_bytes = 0
    file_count = 0
    for fpath in checkpoint_dir.rglob("*"):
        if fpath.is_file():
            total_bytes += fpath.stat().st_size
            file_count += 1
    return {
        "checkpoint_dir": str(checkpoint_dir),
        "total_bytes": total_bytes,
        "total_mb": round(total_bytes / (1024 * 1024), 2),
        "file_count": file_count,
    }


# ---------------------------------------------------------------------------
# Final artifact verification
# ---------------------------------------------------------------------------

REQUIRED_ARTIFACTS = [
    "run_metadata.json",
    "environment.json",
    "config.json",
    "checkpoint_selection.json",
    "training_history.csv",
    "best_checkpoint",
    "test_predictions_image_level.csv",
    "test_predictions_source_group_level.csv",
    "image_level_metrics.json",
    "source_group_level_metrics.json",
    "classification_report_image_level.csv",
    "classification_report_source_group_level.csv",
    "confusion_matrix_image_level.png",
    "confusion_matrix_source_group_level.png",
    "training_curves.png",
    "model_summary_stage1.txt",
    "parameter_count.json",
    "model_size.json",
    "timing.json",
    "run_log.txt",
    "artifact_checksums.json",
]


def verify_run_artifacts(run_dir: Path, run_mode: str = "full") -> None:
    """Verify all required artifacts exist in the run directory.

    In smoke mode, checks a reduced set (checkpointing + predictions required
    even for smoke, to confirm the full pipeline ran).

    Raises RuntimeError listing all missing artifacts.
    """
    run_dir = Path(run_dir)
    missing: List[str] = []

    for name in REQUIRED_ARTIFACTS:
        target = run_dir / name
        if not target.exists():
            missing.append(name)

    config_path = run_dir / "config.json"
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            config = json.load(f)
        if "finetune_epochs_max" in config:
            if not (run_dir / "model_summary_finetune.txt").exists():
                missing.append("model_summary_finetune.txt")

    # Verify run_metadata.status
    meta_path = run_dir / "run_metadata.json"
    if meta_path.exists():
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if meta.get("status") != "completed":
            missing.append(f"run_metadata.status != 'completed' (got {meta.get('status')!r})")

    if missing:
        raise RuntimeError(
            f"Run artifact verification FAILED in {run_dir}:\n"
            + "\n".join(f"  MISSING: {m}" for m in missing)
        )

    print(f"[artifact_utils] Run verification PASSED: {run_dir}")


# ---------------------------------------------------------------------------
# Run log helpers
# ---------------------------------------------------------------------------

def write_run_log(log_lines: List[str], output_path: Path) -> None:
    """Write a list of log lines to run_log.txt."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")
