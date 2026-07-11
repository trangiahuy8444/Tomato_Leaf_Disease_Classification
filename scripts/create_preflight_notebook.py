#!/usr/bin/env python3
"""Generate notebooks/00_kaggle_preflight_cv3c.ipynb — PREFLIGHT_DIAGNOSTIC_ONLY."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "00_kaggle_preflight_cv3c.ipynb"

CELLS = [
    (
        "markdown",
        """# Kaggle Preflight — CV-3C (K0–K4)

**Classification:** `PREFLIGHT_DIAGNOSTIC_ONLY`

Validates Kaggle readiness **without** full-mode training.

- K0 — environment compatibility
- K1 — dataset path compatibility
- K2 — canonical manifest SHA256 verification
- K3 — preprocessing diagnostic (all three models)
- K4 — writable output path
- K5 — **optional** smoke compatibility (NOT auto-run)

Output: `kaggle_preflight_report.json` with `full_training_authorized: false`
""",
    ),
    (
        "code",
        """# Operator configuration — adjust before running on Kaggle
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

# Optional overrides:
# KAGGLE_DATASET_SLUG = "tomatoleaf"
# DATASET_ROOT = Path("/kaggle/input/tomatoleaf")
# MODEL_OUTPUT_BASE = Path("/kaggle/working/colab_artifacts/custom_cnn")

REPORT_PATH = Path("kaggle_preflight_report.json")
CANONICAL_RUN_ID = "v3_1_1_20260626T064606Z"
EXPECTED_COUNTS = {"train": 7596, "val": 1628, "test": 1629}

report = {
    "status": "IN_PROGRESS",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "platform": "kaggle",
    "environment": {},
    "gates": {
        "K5": {"status": "NOT_RUN_OPTIONAL"},
    },
    "full_training_authorized": False,
}
""",
    ),
    (
        "code",
        """# K0 — ENVIRONMENT
import tensorflow as tf

k0 = {"status": "FAIL", "checks": {}}

k0["checks"]["python_version"] = platform.python_version()
k0["checks"]["tensorflow_version"] = tf.__version__
k0["checks"]["keras_version"] = getattr(tf.keras, "__version__", tf.__version__)
k0["checks"]["gpus"] = [d.name for d in tf.config.list_physical_devices("GPU")]
k0["checks"]["gpu_visible"] = len(k0["checks"]["gpus"]) > 0

try:
    mp = tf.keras.mixed_precision.global_policy().name
except Exception as exc:
    mp = f"unavailable: {exc}"
k0["checks"]["mixed_precision_policy"] = mp

try:
    from tensorflow.python.platform import build_info as tf_build

    k0["checks"]["cuda_build"] = {
        "is_cuda_build": tf_build.is_cuda_build(),
        "cuda_version": tf_build.build_info.get("cuda_version", "unknown"),
        "cudnn_version": tf_build.build_info.get("cudnn_version", "unknown"),
    }
except Exception as exc:
    k0["checks"]["cuda_build"] = {"error": str(exc)}

# Import provenance
from src.platform_config import print_import_provenance, detect_execution_platform

k0["checks"]["detected_platform"] = detect_execution_platform()
print_import_provenance()

k0_pass = (
    k0["checks"]["python_version"].startswith("3.")
    and k0["checks"]["tensorflow_version"]
    and k0["checks"]["gpu_visible"]
)
k0["status"] = "PASS" if k0_pass else "FAIL"
report["environment"] = k0["checks"]
report["gates"]["K0"] = k0
print(f"K0: {k0['status']}")
""",
    ),
    (
        "code",
        """# PATH_PORTABILITY_ONLY — platform bootstrap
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
else:
    print("Skipping Colab Drive mount")

from src.platform_config import configure_paths, validate_paths, test_output_writable

_paths = configure_paths(
    model_artifact_subdir="custom_cnn",
    execution_platform=EXECUTION_PLATFORM,
    kaggle_dataset_slug=globals().get("KAGGLE_DATASET_SLUG"),
    dataset_root=globals().get("DATASET_ROOT"),
    model_output_base=globals().get("MODEL_OUTPUT_BASE"),
)

CODE_ROOT = _paths["CODE_ROOT"]
MANIFEST_DIR = _paths["MANIFEST_DIR"]
DATASET_ROOT = _paths["DATASET_ROOT"]
MODEL_OUTPUT_BASE = _paths["MODEL_OUTPUT_BASE"]

if str(CODE_ROOT) not in sys.path:
    sys.path.insert(0, str(CODE_ROOT))

validate_paths(_paths)
print("Path bootstrap OK")
""",
    ),
    (
        "code",
        """# K1 — DATASET PATH COMPATIBILITY
from src.data_pipeline import load_manifest

k1 = {"status": "FAIL", "counts": {}, "samples_checked": []}

for split, expected in EXPECTED_COUNTS.items():
    rows = load_manifest(MANIFEST_DIR, split)
    k1["counts"][split] = len(rows)
    if len(rows) != expected:
        raise ValueError(f"{split}: expected {expected}, got {len(rows)}")

missing = []
classes_seen = set()
for split in ("train", "val", "test"):
    rows = load_manifest(MANIFEST_DIR, split)
    for row in rows[:5]:
        fpath = DATASET_ROOT / row["relative_path"]
        classes_seen.add(row.get("class_name", row.get("label", "?")))
        ok = fpath.exists()
        k1["samples_checked"].append(
            {"split": split, "relative_path": row["relative_path"], "exists": ok}
        )
        if not ok:
            missing.append(str(fpath))

if missing:
    k1["status"] = "FAIL"
    k1["missing_sample_paths"] = missing[:20]
else:
    k1["status"] = "PASS"
    k1["classes_in_sample"] = sorted(classes_seen)

report["gates"]["K1"] = k1
print(f"K1: {k1['status']} counts={k1['counts']}")
""",
    ),
    (
        "code",
        """# K2 — MANIFEST INTEGRITY (canonical SHA256)
from src.data_pipeline import verify_manifest_sha256

k2 = {"status": "FAIL", "canonical_run_id": CANONICAL_RUN_ID}
try:
    verify_manifest_sha256(MANIFEST_DIR)
    k2["status"] = "PASS"
    k2["message"] = "verify_manifest_sha256() succeeded"
except Exception as exc:
    k2["status"] = "FAIL"
    k2["error"] = str(exc)

report["gates"]["K2"] = k2
print(f"K2: {k2['status']}")
""",
    ),
    (
        "code",
        """# K3 — PREPROCESSING DIAGNOSTIC (mandatory for all three models)
from src.preflight_diagnostics import diagnose_preprocessing

k3 = {"status": "FAIL", "models": {}}
model_names = ("custom_cnn", "mobilenetv2", "efficientnetb0")

for name in model_names:
    result = diagnose_preprocessing(
        name,
        dataset_root=DATASET_ROOT,
        manifest_dir=MANIFEST_DIR,
        batch_size=4,
    )
    k3["models"][name] = result
    print(f"  {name}: {result['verdict']}")

verdicts = [k3["models"][m]["verdict"] for m in model_names]
if any(v == "FAIL" for v in verdicts):
    k3["status"] = "FAIL"
elif any(v == "CONDITIONAL_PASS" for v in verdicts):
    k3["status"] = "CONDITIONAL_PASS"
else:
    k3["status"] = "PASS"

report["gates"]["K3"] = k3
print(f"K3: {k3['status']}")
""",
    ),
    (
        "code",
        """# K4 — OUTPUT WRITABILITY
import hashlib

k4 = {"status": "FAIL", "path": str(MODEL_OUTPUT_BASE)}
try:
    test_output_writable(MODEL_OUTPUT_BASE)
    probe = MODEL_OUTPUT_BASE / ".preflight_k4_checksum"
    payload = b"cv3c-k4-probe"
    probe.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    readback = probe.read_bytes()
    probe.unlink()
    if readback != payload:
        raise RuntimeError("readback mismatch")
    k4["status"] = "PASS"
    k4["sha256"] = digest
except Exception as exc:
    k4["status"] = "FAIL"
    k4["error"] = str(exc)

report["gates"]["K4"] = k4
print(f"K4: {k4['status']}")
""",
    ),
    (
        "markdown",
        """## K5 — Optional smoke compatibility (NOT auto-run)

Do **not** run this gate during standard preflight.

If you choose to run K5 manually:
1. Open the relevant training notebook (`01`/`02`/`03` v1_3).
2. Set `RUN_MODE = "smoke"` and `SEEDS_TO_RUN = [42]`.
3. Run one smoke session only.

Any K5 output is `NOT_FOR_REPORTING` / `TECHNICAL_VALIDATION_ONLY`.
""",
    ),
    (
        "code",
        """# Finalize report
gate_statuses = [
    report["gates"].get("K0", {}).get("status"),
    report["gates"].get("K1", {}).get("status"),
    report["gates"].get("K2", {}).get("status"),
    report["gates"].get("K3", {}).get("status"),
    report["gates"].get("K4", {}).get("status"),
]

if all(s == "PASS" for s in gate_statuses):
    report["status"] = "READY_FOR_OPERATOR_REVIEW"
elif any(s == "FAIL" for s in gate_statuses if s):
    report["status"] = "FAIL"
else:
    report["status"] = "CONDITIONAL_REVIEW_REQUIRED"

report["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
report["full_training_authorized"] = False

REPORT_PATH.write_text(json.dumps(report, indent=2))
print(f"Report written: {REPORT_PATH.resolve()}")
print(f"Overall status: {report['status']}")
print("full_training_authorized:", report["full_training_authorized"])
""",
    ),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": [],
}

for cell_type, source in CELLS:
    nb["cells"].append(
        {
            "cell_type": cell_type,
            "metadata": {},
            "source": source.splitlines(keepends=True),
            **({"outputs": [], "execution_count": None} if cell_type == "code" else {}),
        }
    )

OUT.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n")
print(f"Created {OUT}")
