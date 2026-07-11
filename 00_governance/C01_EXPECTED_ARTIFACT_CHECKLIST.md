# C01 — Expected Artifact Checklist (Custom CNN, seed 42, full)

> **Run ID:** C01  
> **Model:** `custom_cnn`  
> **Seed:** 42  
> **Mode:** full  
> **Schema:** `ARTIFACT_SCHEMA_v1_3.md`  
> **Verification helper:** `src/artifact_utils.verify_run_artifacts(run_dir, run_mode="full")`

**Directory pattern:**

```text
colab_artifacts/custom_cnn/custom_cnn_full_seed42_<UTC_TIMESTAMP>/
```

---

## Legend

| Column | Meaning |
|--------|---------|
| **Required** | Must exist for `VALID_OFFICIAL_RUN` |
| **Notebook 04** | Consumed by future `04_model_comparison.ipynb` (contract CV-2) |
| **Presentation** | Consumed by final presentation / report figures |

Custom CNN is **single-stage** — transfer-only artifacts (`model_summary_finetune.txt`, `training_history_finetune.csv`, `checkpoints/finetune/`) are **not applicable**.

---

## Artifact table

| # | Filename | Required | Purpose | Validation rule | Notebook 04 | Presentation |
|---|----------|----------|---------|-----------------|-------------|--------------|
| 1 | `run_metadata.json` | ✅ | Run identity, provenance, status | `model_name=custom_cnn`, `seed=42`, `run_mode=full`, `canonical_eda_run_id=v3_1_1_20260626T064606Z`, `status=completed`, `not_for_reporting=false` | ✅ | Optional |
| 2 | `environment.json` | ✅ | Hardware/software capture | Valid JSON; TensorFlow version recorded | ✅ | Optional |
| 3 | `config.json` | ✅ | Training hyperparameters | `stage1_epochs_max=80`, `learning_rate=0.001`, `early_stopping_patience=10`, `batch_size` present, no `finetune_epochs_max` for Custom CNN | ✅ | Optional |
| 4 | `parameter_count.json` | ✅ | Model size (params) | Valid JSON with trainable/non-trainable counts | ✅ | Optional |
| 5 | `model_summary_stage1.txt` | ✅ | Architecture record | Non-empty text summary | Optional | Optional |
| 6 | `model_summary_finetune.txt` | N/A | TL only | Must **not** be required for Custom CNN | N/A | N/A |
| 7 | `checkpoint_selection.json` | ✅ | Selected checkpoint stage | `selected_stage` present (Custom CNN: `stage1`) | ✅ | Optional |
| 8 | `best_checkpoint/best_model.keras` | ✅ | Global best weights | File exists, size > 0 | Optional | Optional |
| 9 | `checkpoints/stage1/best_model.keras` | Optional | Stage checkpoint | May exist per `StageCheckpointManager` | No | No |
| 10 | `training_history.csv` | ✅ | Epoch metrics | Readable CSV; epoch column monotonic; no all-NaN loss columns | ✅ | ✅ (curves) |
| 11 | `training_history_finetune.csv` | N/A | TL only | Not applicable | N/A | N/A |
| 12 | `training_curves.png` | ✅ | Loss/accuracy plot | PNG readable | Optional | ✅ |
| 13 | `test_predictions_image_level.csv` | ✅ | Per-image test predictions | **1629** rows; unique `image_id`; prob columns sum ≈ 1.0 | ✅ | Optional |
| 14 | `test_predictions_source_group_level.csv` | ✅ | Aggregated SG predictions | Rows ≤ 1481; consistent with image-level aggregation | ✅ | Optional |
| 15 | `image_level_metrics.json` | ✅ | Primary metrics | `accuracy`, `macro_f1` finite; `not_for_reporting=false`; `run_mode=full` | ✅ | ✅ |
| 16 | `source_group_level_metrics.json` | ✅ | SG metrics | `macro_f1` finite; `not_for_reporting=false` | ✅ | ✅ |
| 17 | `classification_report_image_level.csv` | ✅ | Per-class report | 10 classes | Optional | Optional |
| 18 | `classification_report_source_group_level.csv` | ✅ | SG per-class report | Readable | Optional | Optional |
| 19 | `confusion_matrix_image_level.png` | ✅ | Image-level CM | PNG readable | Optional | ✅ |
| 20 | `confusion_matrix_source_group_level.png` | ✅ | SG CM | PNG readable | Optional | Optional |
| 21 | `model_size.json` | ✅ | Checkpoint size | `total_mb` > 0 | ✅ | Optional |
| 22 | `timing.json` | ✅ | Train/eval durations | Valid JSON | ✅ | Optional |
| 23 | `run_log.txt` | ✅ | Operator log | Final line `STATUS=COMPLETED` | ✅ | No |
| 24 | `artifact_checksums.json` | ✅ | Integrity hashes | Re-hash all listed files; no mismatches | ✅ | No |

---

## Canonical data provenance (embedded in metadata / notebook log)

| Field | Expected value |
|-------|----------------|
| `canonical_eda_run_id` | `v3_1_1_20260626T064606Z` |
| Train manifest SHA256 | `467174f686e52cc95c5c0521f0afbbeecfacf0b4d80d16294777bb5b189063a7` |
| Val manifest SHA256 | `d26eba25007962b266709c0ebd67808332ab801f5b3a98d9c172b16c1ccd5338` |
| Test manifest SHA256 | `b2522508995fb193c10744a1c0c8168f9d594f8ab9099c3e8ce0e251e2638538` |
| Train rows | 7596 |
| Val rows | 1628 |
| Test rows | 1629 |
| Classes | 10 |

Source: `src/data_pipeline.py` (`CANONICAL_MANIFEST_SHA256`, `CANONICAL_MANIFEST_COUNTS`).

---

## Automated vs manual checks

| Check | Method |
|-------|--------|
| File presence (rows 1–24 applicable) | `verify_run_artifacts()` |
| Test row count = 1629 | Manual / script on CSV |
| Probability column completeness | Manual / script |
| Duplicate `image_id` | Manual / script |
| Checksum re-verification | Hash files listed in `artifact_checksums.json` |
| Metrics ↔ predictions consistency | Optional recomputation script |

---

## Registry entry template (fill only after validation)

**Do not add to `RESULT_REGISTRY.md` until `C01_POST_RUN_VALIDATION_PROCEDURE.md` returns `VALID_OFFICIAL_RUN`.**

| Field | Value |
|-------|-------|
| Run ID | C01 |
| Model | Custom CNN |
| Seed | 42 |
| Mode | full |
| Run directory | `TO_BE_FILLED_AFTER_RUN` |
| Validation status | `TO_BE_FILLED_AFTER_VALIDATION` |
| Image-level Accuracy | `TO_BE_READ_FROM_ARTIFACT` |
| Image-level Macro F1 | `TO_BE_READ_FROM_ARTIFACT` |
| Source-group Macro F1 | `TO_BE_READ_FROM_ARTIFACT` |
| Selected checkpoint stage | `TO_BE_READ_FROM_ARTIFACT` |
| Checksum status | `TO_BE_FILLED_AFTER_VALIDATION` |
