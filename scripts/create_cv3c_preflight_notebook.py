#!/usr/bin/env python3
"""Generate notebooks/00_kaggle_preflight_cv3c.ipynb — PREFLIGHT_DIAGNOSTIC_ONLY."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "00_kaggle_preflight_cv3c.ipynb"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


cells = [
    md(
        """# Kaggle Preflight — CV-3C (K0–K4)

**Classification:** `PREFLIGHT_DIAGNOSTIC_ONLY`

This notebook validates Kaggle readiness **without** running official full-mode training.

- K0 — environment compatibility
- K1 — dataset path compatibility
- K2 — canonical manifest SHA256 verification
- K3 — preprocessing diagnostics (Custom CNN, MobileNetV2, EfficientNetB0)
- K4 — writable output path
- K5 — **optional** smoke compatibility (NOT auto-run)

**Do not** treat any output here as a scientific result. `full_training_authorized` remains `false`.
"""
    ),
    code(
        """# Operator configuration — PATH_PORTABILITY_ONLY
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

def _detect_execution_platform():
    if Path("/kaggle/input").exists():
        return "kaggle"
    try:
        import google.colab  # noqa: F401
        return "colab"
    except ImportError:
        return "local"

EXECUTION_PLATFORM = _detect_execution_platform()
print(f"EXECUTION_PLATFORM: {EXECUTION_PLATFORM}")

if EXECUTION_PLATFORM == "colab":
    from google.colab import drive
    drive.mount("/content/drive")

# Optional operator overrides:
# KAGGLE_DATASET_SLUG = "tomatoleaf"
# DATASET_ROOT = Path("/kaggle/input/tomatoleaf")
# CODE_ROOT = Path("/kaggle/working/Tomato_Leaf_Disease_Classification")

from src.platform_config import (
    configure_paths,
    validate_paths,
    spot_check_manifest_paths,
    test_output_writable,
    print_import_provenance,
    CANONICAL_RUN_ID,
)

_paths = configure_paths(
    model_artifact_subdir="preflight_cv3c",
    execution_platform=EXECUTION_PLATFORM,
    kaggle_dataset_slug=globals().get("KAGGLE_DATASET_SLUG"),
    dataset_root=globals().get("DATASET_ROOT"),
    code_root=globals().get("CODE_ROOT"),
)

CODE_ROOT = _paths["CODE_ROOT"]
MANIFEST_DIR = _paths["MANIFEST_DIR"]
DATASET_ROOT = _paths["DATASET_ROOT"]
MODEL_OUTPUT_BASE = _paths["MODEL_OUTPUT_BASE"]

if str(CODE_ROOT) not in sys.path:
    sys.path.insert(0, str(CODE_ROOT))

validate_paths(_paths)
spot_check_manifest_paths(MANIFEST_DIR, DATASET_ROOT)
test_output_writable(MODEL_OUTPUT_BASE)
print_import_provenance()

REPORT = {
    "status": "IN_PROGRESS",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "platform": EXECUTION_PLATFORM,
    "environment": {},
    "gates": {
        "K0": {},
        "K1": {},
        "K2": {},
        "K3": {"custom_cnn": {}, "mobilenetv2": {}, "efficientnetb0": {}},
        "K4": {},
        "K5": {"status": "NOT_RUN_OPTIONAL"},
    },
    "full_training_authorized": False,
}
"""
    ),
    code(
        """# K0 — ENVIRONMENT
import tensorflow as tf

k0 = {"status": "FAIL", "checks": {}}

k0["checks"]["python_version"] = platform.python_version()
k0["checks"]["tensorflow_version"] = tf.__version__
try:
    import keras
    k0["checks"]["keras_version"] = keras.__version__
except Exception as exc:
    k0["checks"]["keras_version"] = f"unavailable: {exc}"

gpus = tf.config.list_physical_devices("GPU")
k0["checks"]["gpu_visible"] = len(gpus) > 0
k0["checks"]["gpu_devices"] = [d.name for d in gpus]
k0["checks"]["mixed_precision_policy"] = str(tf.keras.mixed_precision.global_policy())

try:
    from src.reproducibility import capture_environment
    k0["checks"]["capture_environment"] = capture_environment()
except Exception as exc:
    k0["checks"]["capture_environment_error"] = str(exc)

import importlib
for mod_name in (
    "src.data_pipeline",
    "src.model_builders",
    "src.training_utils",
    "src.evaluation_utils",
    "src.artifact_utils",
    "src.reproducibility",
    "src.platform_config",
    "src.preflight_diagnostics",
):
    mod = importlib.import_module(mod_name)
    k0["checks"][f"module_path_{mod_name}"] = getattr(mod, "__file__", "?")

k0_pass = (
    k0["checks"].get("tensorflow_version") is not None
    and "capture_environment_error" not in k0["checks"]
)
k0["status"] = "PASS" if k0_pass else "FAIL"
REPORT["gates"]["K0"] = k0
print("K0:", k0["status"])
"""
    ),
    code(
        """# K1 — DATASET PATH COMPATIBILITY
from src.data_pipeline import load_manifest, CANONICAL_MANIFEST_COUNTS

k1 = {"status": "FAIL", "counts": {}, "samples_checked": []}

for split in ("train", "val", "test"):
    rows = load_manifest(MANIFEST_DIR, split)
    k1["counts"][split] = len(rows)
    expected = CANONICAL_MANIFEST_COUNTS[split]
    if len(rows) != expected:
        k1["status"] = "FAIL"
        k1["error"] = f"{split}: expected {expected}, got {len(rows)}"
        break
else:
    missing = []
    for split in ("train", "val", "test"):
        rows = load_manifest(MANIFEST_DIR, split)
        classes_seen = set()
        for row in rows[:5]:
            fpath = DATASET_ROOT / row["relative_path"]
            classes_seen.add(row.get("class_name", row.get("label", "?")))
            k1["samples_checked"].append({"split": split, "path": str(fpath), "exists": fpath.exists()})
            if not fpath.exists():
                missing.append(str(fpath))
        k1[f"{split}_classes_sample"] = sorted(classes_seen)
    if missing:
        k1["status"] = "FAIL"
        k1["missing_files"] = missing[:10]
    else:
        k1["status"] = "PASS"

REPORT["gates"]["K1"] = k1
print("K1:", k1["status"], k1.get("counts"))
"""
    ),
    code(
        """# K2 — MANIFEST INTEGRITY (canonical SHA256)
from src.data_pipeline import verify_manifest_sha256

k2 = {"status": "FAIL", "canonical_run_id": CANONICAL_RUN_ID}
try:
    verify_manifest_sha256(MANIFEST_DIR)
    k2["status"] = "PASS"
except Exception as exc:
    k2["error"] = str(exc)

REPORT["gates"]["K2"] = k2
print("K2:", k2["status"])
"""
    ),
    code(
        """# K3 — PREPROCESSING DIAGNOSTIC (all three models)
from src.preflight_diagnostics import diagnose_preprocessing

k3 = {"status": "FAIL", "models": {}}
model_names = ("custom_cnn", "mobilenetv2", "efficientnetb0")
any_fail = False
any_conditional = False

for name in model_names:
    result = diagnose_preprocessing(name, DATASET_ROOT, MANIFEST_DIR, batch_size=4, n_rows=8)
    k3["models"][name] = result
    if result["verdict"] == "FAIL":
        any_fail = True
    elif result["verdict"] == "CONDITIONAL_PASS":
        any_conditional = True
    print(f"K3 {name}: {result['verdict']}", result.get("notes", []))

if any_fail:
    k3["status"] = "FAIL"
elif any_conditional:
    k3["status"] = "CONDITIONAL_PASS"
else:
    k3["status"] = "PASS"

REPORT["gates"]["K3"] = k3
print("K3 overall:", k3["status"])
"""
    ),
    code(
        """# K4 — OUTPUT WRITABILITY (canonical probe)
import hashlib

k4 = {"status": "FAIL", "path": str(MODEL_OUTPUT_BASE)}
try:
    test_output_writable(MODEL_OUTPUT_BASE)
    probe = MODEL_OUTPUT_BASE / ".k4_preflight_probe"
    payload = b"k4-preflight-writable"
    probe.write_bytes(payload)
    digest = hashlib.sha256(probe.read_bytes()).hexdigest()
    probe.unlink()
    k4["sha256"] = digest
    k4["status"] = "PASS"
except Exception as exc:
    k4["error"] = str(exc)

REPORT["gates"]["K4"] = k4
print("K4:", k4["status"])
"""
    ),
    md(
        """## K5 — Optional smoke compatibility (NOT auto-run)

**Do not execute this section during standard preflight.**

If you choose to run K5 manually after K0–K4 pass:

1. Open the relevant training notebook (`01` / `02` / `03` v1_3).
2. Set `RUN_MODE = "smoke"` and `SEEDS_TO_RUN = [<one seed>]`.
3. Run one smoke session only.
4. Label all outputs `NOT_FOR_REPORTING` / `TECHNICAL_VALIDATION_ONLY`.

K5 does **not** authorize official full-mode training.
"""
    ),
    code(
        """# Final report — write kaggle_preflight_report.json
gate_statuses = [
    REPORT["gates"]["K0"].get("status"),
    REPORT["gates"]["K1"].get("status"),
    REPORT["gates"]["K2"].get("status"),
    REPORT["gates"]["K3"].get("status"),
    REPORT["gates"]["K4"].get("status"),
]

if all(s == "PASS" for s in gate_statuses):
    REPORT["status"] = "READY_FOR_OPERATOR_REVIEW"
elif any(s == "FAIL" for s in gate_statuses):
    REPORT["status"] = "FAIL"
else:
    REPORT["status"] = "CONDITIONAL_READY_FOR_OPERATOR_REVIEW"

REPORT["full_training_authorized"] = False
REPORT["timestamp_utc"] = datetime.now(timezone.utc).isoformat()

report_path = MODEL_OUTPUT_BASE / "kaggle_preflight_report.json"
report_path.write_text(json.dumps(REPORT, indent=2, default=str))
print(f"Report written: {report_path}")
print(f"Overall status: {REPORT['status']}")
REPORT["status"]
"""
    ),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": cells,
}

OUT.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n")
print(f"Created {OUT}")
