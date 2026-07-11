# Minimal Remote Training Package

> **Phase:** CV-3C (updated from CV-3B)  
> **Date:** 2026-07-11  
> **Purpose:** Define the smallest upload/attach set to run official experiments (notebooks 01–03 v1_3) and Kaggle preflight on a clean remote GPU environment (Kaggle or Colab).

---

## 1. Answer

**The user does NOT need the whole repository.**

A **minimal execution package (Option B)** is sufficient if:

1. Canonical manifests are present and SHA256-verified.
2. Raw images resolve via `DATASET_ROOT / relative_path` from manifests.
3. `src/` and the three v1_3 notebooks are co-located with `PROJECT_ROOT` on `sys.path`.

---

## 2. Minimal package structure

```text
remote_training_package/
├── notebooks/
│   ├── 00_kaggle_preflight_cv3c.ipynb   # PREFLIGHT_REQUIRED (Kaggle pilot)
│   ├── 01_custom_cnn_v1_3.ipynb
│   ├── 02_mobilenetv2_v1_3.ipynb
│   └── 03_efficientnetb0_v1_3.ipynb
├── src/
│   ├── artifact_utils.py
│   ├── data_pipeline.py
│   ├── evaluation_utils.py
│   ├── model_builders.py
│   ├── platform_config.py              # PATH_PORTABILITY_ONLY (CV-3C)
│   ├── preflight_diagnostics.py        # PREFLIGHT_DIAGNOSTIC_ONLY (CV-3C)
│   ├── reproducibility.py
│   ├── training_utils.py
│   └── visualization_utils.py          # imported transitively by evaluation_utils
├── data_contract/
│   └── colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/
│       ├── train_manifest.csv
│       ├── val_manifest.csv
│       ├── test_manifest.csv
│       └── class_mapping.json
└── raw_dataset/tomato/                 # OR attach Kaggle dataset separately
    ├── train/<class>/*.jpg
    └── val/<class>/*.jpg
```

At runtime, Cell 4 detects `EXECUTION_PLATFORM`; Cell 5 calls `src.platform_config.configure_paths()` (operator may override `KAGGLE_DATASET_SLUG`, `DATASET_ROOT`, `CODE_ROOT`).

---

## 3. Package categories (CV-3C)

| Category | Contents |
|----------|----------|
| **TRAINING_REQUIRED** | NB01–03, 7 core `src/` modules + `platform_config.py` |
| **PREFLIGHT_REQUIRED** | `00_kaggle_preflight_cv3c.ipynb`, `preflight_diagnostics.py`, manifests |
| **OPTIONAL_DOCUMENTATION** | `documentation/KAGGLE_PREFLIGHT_AND_C01_OPERATOR_RUNBOOK.md`, governance audits |
| **PROHIBITED_LEGACY** | Non-v1_3 notebooks, legacy manifests, smoke dirs for scientific registration |

---

## 4. Manifest table

| Path | 01 | 02 | 03 | R/W | Classification | Reason |
|------|:--:|:--:|:--:|-----|----------------|--------|
| `notebooks/00_kaggle_preflight_cv3c.ipynb` | ✓ | ✓ | ✓ | R/W | PREFLIGHT_REQUIRED | K0–K4 Kaggle readiness (no training) |
| `notebooks/01_custom_cnn_v1_3.ipynb` | ✓ | — | — | R | TRAINING_REQUIRED | Official Custom CNN trainer |
| `notebooks/02_mobilenetv2_v1_3.ipynb` | — | ✓ | — | R | TRAINING_REQUIRED | Official MobileNetV2 trainer |
| `notebooks/03_efficientnetb0_v1_3.ipynb` | — | — | ✓ | R | TRAINING_REQUIRED | Official EfficientNetB0 trainer |
| `src/platform_config.py` | ✓ | ✓ | ✓ | R | TRAINING_REQUIRED | Platform path configuration |
| `src/preflight_diagnostics.py` | — | — | — | R | PREFLIGHT_REQUIRED | K3 preprocessing diagnostics |
| `src/data_pipeline.py` | ✓ | ✓ | ✓ | R | REQUIRED | Manifest load, SHA256 registry, TF datasets |
| `src/model_builders.py` | ✓ | ✓ | ✓ | R | REQUIRED | Model construction |
| `src/training_utils.py` | ✓ | ✓ | ✓ | R | REQUIRED | Callbacks, training loop, config |
| `src/evaluation_utils.py` | ✓ | ✓ | ✓ | R | REQUIRED | Test metrics and exports |
| `src/artifact_utils.py` | ✓ | ✓ | ✓ | R | REQUIRED | Metadata, checksums, verification |
| `src/reproducibility.py` | ✓ | ✓ | ✓ | R | REQUIRED | `capture_environment()` |
| `src/visualization_utils.py` | ✓ | ✓ | ✓ | R | REQUIRED | Transitive import from evaluation |
| `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/train_manifest.csv` | ✓ | ✓ | ✓ | R | REQUIRED | Canonical train split (7596 rows) |
| `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/val_manifest.csv` | ✓ | ✓ | ✓ | R | REQUIRED | Canonical val split (1628 rows) |
| `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/test_manifest.csv` | ✓ | ✓ | ✓ | R | REQUIRED | Canonical test split (1629 rows) |
| `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/class_mapping.json` | ✓ | ✓ | ✓ | R | REQUIRED | 10-class index mapping |
| `raw_dataset/tomato/` (image tree) | ✓ | ✓ | ✓ | R | REQUIRED | Resolves `relative_path` from manifests |
| `colab_artifacts/custom_cnn/` | ✓ | — | — | W | REQUIRED (write) | Run output root for NB01 |
| `colab_artifacts/mobilenetv2/` | — | ✓ | — | W | REQUIRED (write) | Run output root for NB02 |
| `colab_artifacts/efficientnetb0/` | — | — | ✓ | W | REQUIRED (write) | Run output root for NB03 |
| `colab_artifacts/eda_runs/.../manifests/eda_artifacts/*` | — | — | — | R | OPTIONAL_FOR_VALIDATION | EDA figures/reports; not read by training loop |
| `colab_artifacts/phase3b_smoke_*_inventory*.json` | — | — | — | R | NOT_REQUIRED_FOR_TRAINING | Smoke audit evidence only |
| `colab_artifacts/*/smoke_*` run dirs | — | — | — | R | NOT_REQUIRED_FOR_TRAINING | Smoke runs; not_for_reporting |
| `00_governance/*` | — | — | — | R | DOCUMENTATION_ONLY | Policy; not imported at runtime |
| `documentation/*` | — | — | — | R | DOCUMENTATION_ONLY | Operator guides |
| `reports/*`, `notebooks/00_dataset_eda*`, old `*_v1_1.ipynb` | — | — | — | R | PROHIBITED_LEGACY | Do not use for official runs |
| `notebooks/01_custom_cnn.ipynb` (non-v1_3) | — | — | — | R | PROHIBITED_LEGACY | Superseded by v1_3 |

---

## 5. Transitive import trace (notebooks 01–03)

All three notebooks share the same import surface (Cell 6):

| Module | Direct imports used |
|--------|---------------------|
| `src.data_pipeline` | `verify_manifest_sha256`, `load_manifest`, `load_class_mapping`, `get_class_names`, `build_tf_dataset`, `build_augmentation_layer`, `CANONICAL_RUN_ID` |
| `src.model_builders` | `extract_parameter_counts`, `assemble_parameter_count_report`, `save_model_summary`, model builders, `apply_finetune_unfreeze` (02/03) |
| `src.training_utils` | `set_global_seed`, `run_training_stage`, `load_best_checkpoint`, `export_training_history`, `build_training_config`, `prepare_run_data_splits`, `StageCheckpointManager`, `REGISTERED_EARLY_STOPPING_PATIENCE` |
| `src.reproducibility` | `capture_environment` |
| `src.evaluation_utils` | prediction, metrics, CSV/PNG exports |
| `src.artifact_utils` | metadata lifecycle, checksums, `verify_run_artifacts` |

`prepare_run_data_splits` (smoke mode) imports `build_smoke_subset`, `build_smoke_test_subset_by_source_groups` from `src.data_pipeline` — no other `src/` modules required for full mode.

**sys.path:** Cell 5 inserts `str(CODE_ROOT)` at index 0 (`PROJECT_ROOT` is a backward-compatible alias). `CODE_ROOT` must contain the `src/` directory.

**Hash registry:** Embedded in `src/data_pipeline.py` as `CANONICAL_MANIFEST_SHA256` — no separate file read.

---

## 6. Kaggle upload/attach checklist

1. Create Kaggle Dataset **code bundle**: `notebooks/` (4 files incl. preflight) + `src/` (9 files) + manifests (4 files).
2. Attach official image dataset `kaustubhb999/tomatoleaf` (or private copy with identical tree).
3. **First:** run `00_kaggle_preflight_cv3c.ipynb` K0–K4; return `kaggle_preflight_report.json`.
4. In training notebook Cell 5, set `KAGGLE_DATASET_SLUG` (or explicit `DATASET_ROOT`).
5. Enable **Internet** for first TL model build (ImageNet weights).
6. Persist `/kaggle/working/` as Output dataset after each session.

---

## 7. Colab Drive checklist

1. Clone/sync full repo or minimal package to `MyDrive/Tomato_Leaf_Disease_Classification/`.
2. Cell 4 auto-mounts Drive when `EXECUTION_PLATFORM=colab`.
3. Cell 5 defaults via `platform_config`: `CODE_ROOT = /content/drive/MyDrive/Tomato_Leaf_Disease_Classification`.
4. Confirm path validation and spot-check pass.
5. For C01: `01_custom_cnn_v1_3.ipynb` → `RUN_MODE="full"`, `SEEDS_TO_RUN=[42]`.

---

## 8. Files that must NOT be used

- Non-v1_3 training notebooks (`*_v1_1.ipynb`, `*_v1_2.ipynb`, undecorated `01_custom_cnn.ipynb`, etc.)
- Legacy flat manifest path `colab_artifacts/manifests/` (superseded by `eda_runs/v3_1_1_.../manifests/`)
- Kaggle original train/val split as training labels (canonical manifests only)
- Smoke run directories for scientific registration

---

## 9. Canonical path verification procedure

```python
from pathlib import Path
from src.data_pipeline import verify_manifest_sha256, load_manifest, CANONICAL_MANIFEST_COUNTS

MANIFEST_DIR = Path("<MANIFEST_ROOT>")
DATASET_ROOT = Path("<DATASET_ROOT>")

verify_manifest_sha256(MANIFEST_DIR)
for split in ("train", "val", "test"):
    rows = load_manifest(MANIFEST_DIR, split)
    assert len(rows) == CANONICAL_MANIFEST_COUNTS[split]

sample = load_manifest(MANIFEST_DIR, "train")[0]
assert (DATASET_ROOT / sample["relative_path"]).exists(), sample["relative_path"]
print("PATH CONTRACT OK")
```

---

## 10. Storage categories (evidence-based)

| Category | Size | Basis |
|----------|------|-------|
| Minimal code + manifests | ~15–25 MB | MEASURED (repo file sizes; excludes images) |
| Raw dataset (images) | ~1.1 GB class | ESTIMATED (Kaggle tomatoleaf; ~11k JPEGs) |
| Per-run smoke artifacts | 11–110 MB | MEASURED (`phase3b_smoke_v1_3_inventory_20260627T015322Z.json`) |
| 9-run artifact lower bound (smoke-scale) | ~535 MB | MEASURED (3 smoke runs × 3 seeds extrapolation) |
| 9-run full-mode upper bound | ~0.7–1.5 GB | ESTIMATED (extra stage checkpoints + longer histories; checkpoint-dominated) |

Full-mode duration: **UNKNOWN** from repo (smoke `timing.json` exists but does not predict full-mode reliably).
