# Training Execution Guide Index

> **Date:** 2026-07-11 (CV-3C)  
> **Purpose:** Classify operational guides — current vs historical.

---

## CURRENT

| Guide | Scope |
|-------|-------|
| `COLAB_TRAINING_GUIDE_v1_3.md` | Canonical Colab training for notebooks 01–03 v1_3 |
| `C01_CUSTOM_CNN_FULL_RUNBOOK.md` | C01 full-mode Colab procedure (seed 42) |
| `MINIMAL_REMOTE_TRAINING_PACKAGE.md` | Minimal upload set for Kaggle/Colab |
| `KAGGLE_PREFLIGHT_AND_C01_OPERATOR_RUNBOOK.md` | Kaggle K0–K4 preflight + post-review C01 path |

---

## CURRENT_WITH_PLATFORM_SCOPE

| Guide | Scope |
|-------|-------|
| `KAGGLE_9_RUN_CAMPAIGN_PLAN.md` | 9-run campaign (3 models × 3 seeds); post-CV-3C `SEEDS_TO_RUN` on all notebooks |
| `KAGGLE_ARTIFACT_PERSISTENCE_RUNBOOK.md` | Persist Kaggle run artifacts to local repo |
| `COLAB_FULL_EXPERIMENT_EXECUTION_PLAN_CV2.md` | Full experiment sequencing (Colab-primary; Kaggle path added in CV-3C) |
| `LOCAL_GPU_FULL_TRAINING_GUIDE.md` | Local GPU option (`EXECUTION_PLATFORM=local` via `platform_config`) |

---

## HISTORICAL

| Guide | Notes |
|-------|-------|
| `COLAB_TRAINING_GUIDE_v1.md` | Pre-v1_3 smoke era |
| `COLAB_TRAINING_GUIDE_v1_1.md` | Intermediate; superseded by v1_3 |
| `COLAB_TRAINING_GUIDE_v1_2.md` | Intermediate; superseded by v1_3 |

---

## SUPERSEDED

| Guide | Superseded by |
|-------|---------------|
| Non-`v1_3` training notebooks (`01_custom_cnn.ipynb`, etc.) | `*_v1_3.ipynb` |
| `ARTIFACT_SCHEMA.md` | `ARTIFACT_SCHEMA_v1_3.md` |

---

## DO_NOT_USE_FOR_OFFICIAL_RUNS

| Asset | Reason |
|-------|--------|
| `notebooks/00_dataset_eda*.ipynb` (non-canonical manifests) | INVALID_FOR_TRAINING manifests |
| Smoke run directories (`smoke_*`) | `NOT_FOR_REPORTING` |
| `notebooks/00_kaggle_preflight_cv3c.ipynb` output | Diagnostic only — not scientific results |
| Legacy notebooks without `v1_3` suffix | Wrong artifact schema / protocol |

---

## C01 Colab compatibility (CV-3C)

**Classification:** `RUNBOOK_SUPPLEMENT`

- `C01_CUSTOM_CNN_FULL_RUNBOOK.md` remains valid.
- CV-3C adds platform-aware Cells 4–5 (Colab behavior preserved when `EXECUTION_PLATFORM=colab`).
- Operator may use same `SEEDS_TO_RUN = [42]` and `RUN_MODE = full` on Colab without workflow change.
- For Kaggle C01: complete preflight first; then apply path overrides per `KAGGLE_PREFLIGHT_AND_C01_OPERATOR_RUNBOOK.md`.
