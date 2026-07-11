# CV-3C Scientific Configuration Invariance Audit

> **Date:** 2026-07-11  
> **Method:** Before/after semantic diff — notebooks 01–03 only (cells 1, 6–11 scientific pipeline unchanged except path variable sources).

---

## 1. Dataset configuration

| Field | NB01 | NB02 | NB03 | Changed? |
|-------|------|------|------|:--------:|
| Canonical run ID | `v3_1_1_20260626T064606Z` | same | same | No |
| Manifest files | train/val/test + class_mapping | same | same | No |
| Split counts | 7596 / 1628 / 1629 | same | same | No |
| `IMAGE_SIZE` | `(224, 224)` | same | same | No |
| `BATCH_SIZE` | `32` | same | same | No |

---

## 2. Training configuration

| Field | NB01 | NB02 | NB03 | Changed? |
|-------|------|------|------|:--------:|
| Optimizer | `Adam` (from `config`) | same | same | No |
| Learning rate | `config['stage1_learning_rate']` / finetune LR | same | same | No |
| Epoch maximum | from `get_training_config` | same | same | No |
| `PATIENCE_EARLY_STOP` | `10` | same | same | No |
| `PATIENCE_REDUCE_LR` | `5` | same | same | No |
| Callbacks | EarlyStopping + ReduceLROnPlateau (training_utils) | same | same | No |

---

## 3. Model configuration

| Field | NB01 | NB02 | NB03 | Changed? |
|-------|------|------|------|:--------:|
| Architecture | Custom CNN | MobileNetV2 FE+FT | EfficientNetB0 FE+FT | No |
| Backbone weights | N/A | ImageNet | ImageNet | No |
| `fine_tune_at` | N/A | from config | from config | No |
| BN policy | N/A | from `apply_finetune_unfreeze` | same | No |
| `preprocess_fn` | `None` (CNN internal Rescaling) | MobileNetV2 `preprocess_input` | EfficientNet `preprocess_input` | No |

---

## 4. Evaluation configuration

| Field | Changed? |
|-------|:--------:|
| Image-level metrics | No |
| Source-group-level metrics | No |
| Checkpoint selection (val metric) | No |
| Test isolation (post-training only) | No |

---

## 5. CV-3C change classification

| Change | Classification |
|--------|----------------|
| `SEEDS_TO_RUN` on NB02/03 | `EXECUTION_CONTROL_ONLY` |
| Platform path layer (`platform_config`) | `PATH_PORTABILITY_ONLY` |
| Preflight notebook + diagnostics | `PREFLIGHT_DIAGNOSTIC_ONLY` |
| Scientific hyperparameters | **None** |

---

## 6. EfficientNet preprocessing

- **Code unchanged** in `model_builders.py`, `data_pipeline.py`, NB03 training cells.
- K3 diagnostic implemented in `src/preflight_diagnostics.py` — reports tensor ranges and flags potential double-normalization as `CONDITIONAL_PASS` without patching.
- **Actual Kaggle verdict:** PENDING (no Kaggle runtime in CV-3C).

---

## 7. Verdict

# SCIENTIFIC_CONFIGURATION_INVARIANCE: PASS

No prohibited `SCIENTIFIC_CHANGE` detected in CV-3C scope.
