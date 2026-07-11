#!/usr/bin/env python3
"""Apply CV-3C notebook patches — EXECUTION_CONTROL_ONLY + PATH_PORTABILITY_ONLY."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"

SEEDS_TO_RUN_BLOCK = '''# Official campaign seeds (frozen policy — do not remove seeds from this list)
SEEDS       = [42, 123, 2026]

# EXECUTION_CONTROL_ONLY: which seeds to run in THIS session (subset of SEEDS)
# C01/M01/E01: [42]  |  C02/M02/E02: [123]  |  C03/M03/E03: [2026]
SEEDS_TO_RUN = [42]

_official_seed_set = set(SEEDS)
_seeds_to_run_set = set(SEEDS_TO_RUN)
if not _seeds_to_run_set.issubset(_official_seed_set):
    raise ValueError(
        f"SEEDS_TO_RUN {sorted(_seeds_to_run_set)} must be a subset of official SEEDS {SEEDS}"
    )
if not SEEDS_TO_RUN:
    raise ValueError("SEEDS_TO_RUN must not be empty")
if len(SEEDS_TO_RUN) != len(_seeds_to_run_set):
    raise ValueError("SEEDS_TO_RUN must not contain duplicate seeds")
'''

CELL4 = '''# PATH_PORTABILITY_ONLY — platform bootstrap (Colab Drive only on Colab)
import os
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
    print("Drive mounted")
else:
    print("Skipping Colab Drive mount")
'''


def cell5_source(model_subdir: str) -> str:
    return f'''# PATH_PORTABILITY_ONLY — configurable roots (Kaggle / Colab / local)
import sys
from pathlib import Path

# Operator overrides (optional):
# EXECUTION_PLATFORM = "kaggle"
# KAGGLE_DATASET_SLUG = "tomatoleaf"   # /kaggle/input/<slug>/
# DATASET_ROOT = Path("/kaggle/input/tomatoleaf")

from src.platform_config import (
    configure_paths,
    validate_paths,
    spot_check_manifest_paths,
    test_output_writable,
    print_import_provenance,
    CANONICAL_RUN_ID,
)

_paths = configure_paths(
    model_artifact_subdir="{model_subdir}",
    execution_platform=EXECUTION_PLATFORM,
    kaggle_dataset_slug=globals().get("KAGGLE_DATASET_SLUG"),
    dataset_root=globals().get("DATASET_ROOT"),
)

CODE_ROOT = _paths["CODE_ROOT"]
PROJECT_ROOT = CODE_ROOT  # backward-compatible alias
MANIFEST_DIR = _paths["MANIFEST_DIR"]
DATASET_ROOT = _paths["DATASET_ROOT"]
MODEL_OUTPUT_BASE = _paths["MODEL_OUTPUT_BASE"]

if str(CODE_ROOT) not in sys.path:
    sys.path.insert(0, str(CODE_ROOT))

validate_paths(_paths)
spot_check_manifest_paths(MANIFEST_DIR, DATASET_ROOT)
test_output_writable(MODEL_OUTPUT_BASE)
print_import_provenance()

print(f"CODE_ROOT: {{CODE_ROOT}}")
print(f"MANIFEST_DIR: {{MANIFEST_DIR}}")
print(f"DATASET_ROOT: {{DATASET_ROOT}}")
print(f"MODEL_OUTPUT_BASE: {{MODEL_OUTPUT_BASE}}")
'''


MODELS = {
    "01_custom_cnn_v1_3.ipynb": ("custom_cnn", "full"),
    "02_mobilenetv2_v1_3.ipynb": ("mobilenetv2", "smoke"),
    "03_efficientnetb0_v1_3.ipynb": ("efficientnetb0", "smoke"),
}


def patch_cell1(src: str, default_run_mode: str) -> str:
    # Replace SEEDS block
    if "SEEDS_TO_RUN" in src and "SEEDS       = [42, 123, 2026]" in src:
        # already has block - ensure duplicate check
        if "duplicate seeds" not in src:
            src = src.replace(
                'if not SEEDS_TO_RUN:\n    raise ValueError("SEEDS_TO_RUN must not be empty")',
                'if not SEEDS_TO_RUN:\n    raise ValueError("SEEDS_TO_RUN must not be empty")\n'
                'if len(SEEDS_TO_RUN) != len(_seeds_to_run_set):\n'
                '    raise ValueError("SEEDS_TO_RUN must not contain duplicate seeds")',
            )
    else:
        src = re.sub(
            r"# Official campaign seeds.*?\n(?:.*\n)*?SMOKE_TEST_SOURCE_GROUPS = 20",
            lambda m: m.group(0).split("SEEDS")[0] + SEEDS_TO_RUN_BLOCK.split("if len(SEEDS_TO_RUN)")[0]
            + "if len(SEEDS_TO_RUN) != len(_seeds_to_run_set):\n"
            + "    raise ValueError(\"SEEDS_TO_RUN must not contain duplicate seeds\")\n\n"
            + "BATCH_SIZE  = 32\n"
            + "PATIENCE_EARLY_STOP = 10   # TRAINING_PROTOCOL_v1.md §8 (preregistered)\n"
            + "PATIENCE_REDUCE_LR  = 5\n"
            + "IMAGE_SIZE  = (224, 224)\n\n"
            + "SMOKE_TRAIN_N = 200\n"
            + "SMOKE_VAL_N   = 50\n"
            + "SMOKE_TEST_SOURCE_GROUPS = 20",
            src,
            count=1,
            flags=re.DOTALL,
        )
        if "SEEDS_TO_RUN" not in src:
            # fallback: insert after SEEDS line
            src = re.sub(
                r"SEEDS\s*=\s*\[42, 123, 2026\]\n",
                SEEDS_TO_RUN_BLOCK + "\n",
                src,
                count=1,
            )

    # Update prints
    if "SEEDS (official campaign)" not in src:
        src = re.sub(
            r"print\(f'MODEL: \{MODEL_NAME\} \| RUN_MODE: \{RUN_MODE\} \| SEEDS: \{SEEDS\}'\)",
            "print(f'MODEL: {MODEL_NAME} | RUN_MODE: {RUN_MODE}')\n"
            "print(f'SEEDS (official campaign): {SEEDS}')\n"
            "print(f'SEEDS_TO_RUN (this session): {SEEDS_TO_RUN}')",
            src,
        )
    return src


def patch_notebook(nb_path: Path, model_subdir: str, default_run_mode: str) -> None:
    nb = json.loads(nb_path.read_text())
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if i == 1:
            cell["source"] = patch_cell1(src, default_run_mode).splitlines(keepends=True)
        elif i == 4:
            cell["source"] = CELL4.splitlines(keepends=True)
        elif i == 5:
            cell["source"] = cell5_source(model_subdir).splitlines(keepends=True)
        elif "for seed in SEEDS:" in src:
            cell["source"] = src.replace("for seed in SEEDS:", "for seed in SEEDS_TO_RUN:").splitlines(keepends=True)

    nb_path.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n")
    print(f"Patched {nb_path.name}")


def main() -> None:
    for fname, (subdir, run_mode) in MODELS.items():
        patch_notebook(NB_DIR / fname, subdir, run_mode)


if __name__ == "__main__":
    main()
