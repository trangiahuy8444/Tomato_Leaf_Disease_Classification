# CV_PROJECT_SCOPE.md — Computer Vision Scientific Scope Freeze

> **Phase:** CV-1 — Scientific Scope Freeze & Governance Reconciliation  
> **Created:** 2026-07-10  
> **Status:** `FROZEN` — do not modify without entry in `DECISION_LOG.md`  
> **Parent project:** `Tomato_Leaf_Disease_Classification` (originally Deep Learning)  
> **Governance:** One project, two academic deliverables, shared data foundation.

---

## 1. Purpose

This document locks the scientific scope for:

1. **Midterm Computer Vision** — Custom CNN from scratch.
2. **Final Computer Vision** — Transfer Learning comparison on a locked Custom CNN baseline.

All official experiments must trace to canonical notebooks, canonical manifests,
and governance records listed in Section 4.

---

## 2. Midterm Computer Vision

### 2.1 Title

**"Xây dựng mô hình CNN trong nhận diện và phân loại bệnh trên lá cà chua từ hình ảnh."**

### 2.2 Scientific scope (frozen)

```text
Canonical Dataset / EDA
    → preprocessing
    → augmentation (train only)
    → data pipeline
    → Custom CNN (from scratch)
    → training (3 seeds)
    → validation-driven checkpoint selection
    → official test evaluation (once per seed)
    → image-level metrics (primary)
    → source-group-level metrics (secondary, methodological)
    → confusion matrix
    → per-class analysis
    → learning curves
    → error analysis
    → conclusion
```

### 2.3 In scope

| Component | Canonical reference |
|---|---|
| EDA & manifests | `notebooks/00_dataset_eda_v3_1_1.ipynb` + run in `CANONICAL_EDA_RUN.md` |
| Data pipeline | `src/data_pipeline.py` |
| Custom CNN architecture | `src/model_builders.py` → `build_custom_cnn()` |
| Training | `notebooks/01_custom_cnn_v1_3.ipynb`, `RUN_MODE="full"` |
| Protocols | `TRAINING_PROTOCOL_v1.md` (Custom CNN sections), `EVALUATION_PROTOCOL_v1.md` |
| Evaluation | `src/evaluation_utils.py` |

### 2.4 Out of scope (midterm primary experiments)

* MobileNetV2 training or results as primary midterm content.
* EfficientNetB0 training or results as primary midterm content.
* `04_model_comparison.ipynb` (does not exist yet).
* Cross-model comparison or Transfer Learning discussion as primary experiment.
* Smoke-mode metrics (`not_for_reporting: true`).
* V2 invalid manifests (see Section 4.4).

### 2.5 Evaluation emphasis

| Level | Role in midterm |
|---|---|
| Image-level | **Primary** — accuracy, macro/weighted P/R/F1, per-class, confusion matrix |
| Source-group-level | **Secondary** — required by `EVALUATION_PROTOCOL_v1.md` and EDA audit conditions; report alongside image-level, not instead of it |

---

## 3. Final Computer Vision

### 3.1 Title

**"Ứng dụng Transfer Learning và so sánh các mô hình học sâu trong nhận diện và phân loại bệnh trên lá cà chua từ hình ảnh."**

### 3.2 Scientific scope (frozen)

```text
Reuse canonical data pipeline (locked manifests)
    → reuse locked Custom CNN baseline (full-mode, 3 seeds — from midterm)
    → MobileNetV2 feature extraction (stage 1)
    → MobileNetV2 fine-tuning (stage 2)
    → EfficientNetB0 feature extraction (stage 1)
    → EfficientNetB0 fine-tuning (stage 2)
    → 3-seed aggregation per model
    → fair model comparison (same manifests, same augmentation, same seeds)
    → complexity / performance trade-off analysis
    → cross-model error analysis
    → conclusion
```

### 3.3 Dependency (mandatory)

```text
Final CV  DEPENDS ON  locked Midterm Custom CNN full artifacts
```

Rules:

1. Custom CNN full-mode runs (3 seeds) must complete and be registered in
   `RESULT_REGISTRY.md` before Transfer Learning full runs begin.
2. Custom CNN baseline artifacts must not be re-run or replaced after lock
   without a `DECISION_LOG.md` entry and user approval.
3. MobileNetV2 and EfficientNetB0 must use the **same** canonical manifests
   as Custom CNN — no re-split, no alternate manifests.

### 3.4 In scope (final only)

| Component | Canonical reference |
|---|---|
| Custom CNN baseline | Locked artifacts from midterm (`01_custom_cnn_v1_3`, full mode) |
| MobileNetV2 | `notebooks/02_mobilenetv2_v1_3.ipynb` |
| EfficientNetB0 | `notebooks/03_efficientnetb0_v1_3.ipynb` |
| Model comparison | `04_model_comparison.ipynb` — **CREATE in Phase CV-8** |
| Inference demo | `05_inference_demo.ipynb` — **CREATE in Phase CV-9** |
| Model selection | `MODEL_SELECTION_POLICY.md` — primary: mean test Macro F1 (3 seeds) |

---

## 4. Canonical Asset Registry

### 4.1 Canonical EDA notebook

| Asset | Path | Status |
|---|---|---|
| EDA notebook | `notebooks/00_dataset_eda_v3_1_1.ipynb` | `CANONICAL` |
| EDA run guide | `documentation/COLAB_RUN_GUIDE_v3_1_1.md` | `CANONICAL` |

### 4.2 Canonical training notebooks

| Model | Notebook | Guide |
|---|---|---|
| Custom CNN | `notebooks/01_custom_cnn_v1_3.ipynb` | `documentation/COLAB_TRAINING_GUIDE_v1_3.md` |
| MobileNetV2 | `notebooks/02_mobilenetv2_v1_3.ipynb` | same |
| EfficientNetB0 | `notebooks/03_efficientnetb0_v1_3.ipynb` | same |

Superseded for official experiments: `01/02/03.ipynb`, `*_v1_1.ipynb`, `*_v1_2.ipynb`.

### 4.3 Canonical EDA run

**Do not hardcode counts or SHA256 here.** Authoritative record:

→ `00_governance/CANONICAL_EDA_RUN.md`

Summary pointer:

| Field | Reference |
|---|---|
| `run_id` | `v3_1_1_20260626T064606Z` |
| Status | `CANONICAL_FOR_TRAINING` |
| Manifest path | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/` |
| SHA256 verification | `src/data_pipeline.py` → `CANONICAL_MANIFEST_SHA256` |

### 4.4 Explicitly prohibited for official training

| Asset | Reason | Action |
|---|---|---|
| `colab_artifacts/manifests/` (V2 decompressed) | `INVALID_FOR_TRAINING — SOURCE-LINEAGE LEAKAGE` | `DO_NOT_USE` |
| `tomato_eda_artifacts.zip` (project root) | V2 artifact, SHA256 `90ce5be2…` | `DO_NOT_USE` |
| All `*_smoke_*` run directories | `NOT_FOR_REPORTING` / technical validation only | `DO_NOT_USE` for scientific reporting |
| `notebooks/00_dataset_eda.ipynb` through `v3_1` (not v3_1_1) | Superseded | Archive only |
| `notebooks/01/02/03` without `_v1_3` suffix | Superseded | Archive only |

### 4.5 Shared `src/` modules (canonical)

| Module | Role |
|---|---|
| `src/data_pipeline.py` | Manifest load, SHA256 verify, `tf.data` build |
| `src/model_builders.py` | Architecture construction |
| `src/training_utils.py` | Training loop, callbacks, checkpoint manager |
| `src/evaluation_utils.py` | Metrics, confusion matrix, curves |
| `src/artifact_utils.py` | Run metadata, verification |
| `src/reproducibility.py` | Seed, environment capture |
| `src/data_utils.py` | EDA logic (embedded in EDA notebook as `eda_src/`) |
| `src/visualization_utils.py` | EDA plots |

### 4.6 Artifact schema (implementation version)

| Schema document | Applies to |
|---|---|
| `00_governance/ARTIFACT_SCHEMA.md` | Pre-v1_3 flat-file design (historical) |
| `00_governance/ARTIFACT_SCHEMA_v1_3.md` | `*_v1_3.ipynb` per-run directories (**canonical for training**) |

---

## 5. Cross-references

| Topic | Document |
|---|---|
| Canonical EDA run | `CANONICAL_EDA_RUN.md` |
| Training hyperparameters | `TRAINING_PROTOCOL_v1.md` |
| Evaluation metrics | `EVALUATION_PROTOCOL_v1.md` |
| Protocol vs code drift | `PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md` |
| Smoke v1.3 evidence | `SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` |
| Scientific results registry | `RESULT_REGISTRY.md` |
| Project status (CV track) | `PROJECT_STATUS.md` § Computer Vision Track |

---

## 6. Phase CV-2 — Custom CNN Pre-Full Readiness Gate (plan only)

> **Status:** PLANNED — not executed in CV-1. No full training in CV-2.

### 6.1 Objective

Validate that `01_custom_cnn_v1_3.ipynb` is ready for `RUN_MODE="full"` on Colab
**without executing full training**.

### 6.2 Gate checklist (15 items)

| # | Check | How to verify |
|---|---|---|
| 1 | Canonical notebook identity | File = `notebooks/01_custom_cnn_v1_3.ipynb` |
| 2 | Canonical manifest path | `MANIFEST_DIR` → `eda_runs/v3_1_1_20260626T064606Z/manifests/` |
| 3 | Manifest SHA256 | `verify_manifest_sha256()` passes at notebook startup |
| 4 | `RUN_MODE` configuration | Cell 01: `RUN_MODE = "full"` before Colab run |
| 5 | Seeds | `SEEDS = [42, 123, 2026]` |
| 6 | Training config | `build_training_config`: stage1_epochs_max=80, LR=1e-3, patience=10 |
| 7 | Augmentation train-only | `augmentation_layer` on train_ds only; val/test `None` |
| 8 | Val/test isolation | No augmentation on val/test; test evaluated once post-checkpoint |
| 9 | Checkpoint policy | `StageCheckpointManager(two_stage=False)`; monitor `val_loss` |
| 10 | Expected artifact list | Per `ARTIFACT_SCHEMA_v1_3.md` §2 + `artifact_utils.REQUIRED_ARTIFACTS` |
| 11 | Failure handling | try/except → `mark_run_failed`, `STATUS=FAILED` in run_log |
| 12 | Google Drive output path | `colab_artifacts/custom_cnn/{model}_full_seed{N}_{timestamp}/` |
| 13 | Storage requirements | ~5–15 MB per seed checkpoint + PNGs; plan ≥500 MB free on Drive |
| 14 | Execution workflow | 1 seed per Colab session recommended; sync `src/` before each run |
| 15 | Colab procedure | See `documentation/COLAB_TRAINING_GUIDE_v1_3.md` + checklist below |

### 6.3 Exact Colab run procedure (CV-3 precursor)

```text
1. Upload/sync project to Google Drive:
   /content/drive/MyDrive/Tomato_Leaf_Disease_Classification/
2. Verify canonical manifests exist (from CANONICAL_EDA_RUN.md paths).
3. Verify raw dataset at: raw_dataset/tomato/ (Kaggle download).
4. Open notebooks/01_custom_cnn_v1_3.ipynb on Colab GPU runtime.
5. Set RUN_MODE = "full" in cell 01.
6. Runtime → Run all.
7. After each seed completes: verify run_log.txt ends STATUS=COMPLETED.
8. Export/copy run directory to workspace colab_artifacts/custom_cnn/.
9. Repeat for seeds 42, 123, 2026 (or all in one session if GPU time allows).
10. Do NOT register metrics until Cursor audits full-mode artifacts (Phase CV-3).
```

### 6.4 CV-2 exit criteria

* All 15 gate checks documented PASS.
* `READY_FOR_FULL_TRAINING` confirmed (see `SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md`).
* No scientific blockers in `PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md`.
* User approval to proceed to Phase CV-3 (full Custom CNN experiment).

---

## 7. Version history

| Date | Phase | Change |
|---|---|---|
| 2026-07-10 | CV-1 | Initial scope freeze for Computer Vision midterm + final |
