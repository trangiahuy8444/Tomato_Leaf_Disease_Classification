# MODEL_COMPARISON_INPUT_CONTRACT_CV2.md

> **Phase:** CV-2 (design contract for Phase CV-8)  
> **Date:** 2026-07-10  
> **Status:** `04_model_comparison.ipynb` — **PLANNED, NOT IMPLEMENTED**

---

## 1. Purpose

Notebook 04 must aggregate **official full-mode artifacts only** into comparison tables and figures. It must **reject** smoke runs and unvalidated directories.

---

## 2. Input contract — per run directory

**Path pattern:**

```text
colab_artifacts/<model_name>/<model_name>_full_seed<seed>_<UTC_timestamp>/
```

Where `<model_name>` ∈ `{custom_cnn, mobilenetv2, efficientnetb0}` and `<seed>` ∈ `{42, 123, 2026}`.

### Required files (from `ARTIFACT_SCHEMA_v1_3.md` + `artifact_utils.REQUIRED_ARTIFACTS`)

| File | Required | Notes |
|------|----------|-------|
| `run_metadata.json` | ✅ | `status=completed`, `run_mode=full`, `not_for_reporting=false` |
| `config.json` | ✅ | Must match model + seed |
| `environment.json` | ✅ | Provenance |
| `checkpoint_selection.json` | ✅ | TL: both stages recorded |
| `best_checkpoint/best_model.keras` | ✅ | Global best |
| `training_history.csv` | ✅ | |
| `training_history_finetune.csv` | TL only | |
| `test_predictions_image_level.csv` | ✅ | 1629 rows expected (full) |
| `test_predictions_source_group_level.csv` | ✅ | |
| `image_level_metrics.json` | ✅ | Primary metrics source |
| `source_group_level_metrics.json` | ✅ | Secondary |
| `classification_report_image_level.csv` | ✅ | |
| `classification_report_source_group_level.csv` | ✅ | |
| `confusion_matrix_image_level.png` | ✅ | |
| `confusion_matrix_source_group_level.png` | ✅ | |
| `parameter_count.json` | ✅ | |
| `model_size.json` | ✅ | |
| `timing.json` | ✅ | If comparable methodology documented |
| `artifact_checksums.json` | ✅ | Re-verify on ingest |
| `run_log.txt` | ✅ | Must end `STATUS=COMPLETED` |

---

## 3. Invalid-run rejection rules

Reject a directory if **any**:

| Rule | Check |
|------|-------|
| Smoke mode | `run_metadata.run_mode == "smoke"` |
| Not for reporting | `not_for_reporting == true` in metadata or metrics JSON |
| Incomplete | `status != "completed"` |
| Checksum failure | `artifact_checksums.json` mismatch on re-hash |
| Wrong manifest | `canonical_eda_run_id != v3_1_1_20260626T064606Z` |
| Duplicate seed | Two `full` dirs same model+seed → flag `REQUIRES_MANUAL_REVIEW` |
| Missing metrics | Any required JSON/CSV absent |
| Test row mismatch | `test_predictions_image_level.csv` rows ≠ 1629 (full) |

**Never** select among duplicate runs by test Macro F1. Use provenance rule: earliest `VALID_OFFICIAL_RUN` after validation gate, or manual decision logged in `DECISION_LOG.md`.

---

## 4. Per-model aggregation

For each model, collect **3 valid seed rows**:

| Field | Source |
|-------|--------|
| `seed` | `run_metadata.json` |
| `accuracy` | `image_level_metrics.json` |
| `macro_precision`, `macro_recall`, `macro_f1` | `image_level_metrics.json` |
| `sg_macro_f1` | `source_group_level_metrics.json` |
| `total_params` | `parameter_count.json` |
| `model_size_mb` | `model_size.json` |
| `train_wall_time_s` | `timing.json` (if defined consistently) |
| `selected_checkpoint_stage` | `checkpoint_selection.json` |

**Aggregate across seeds:**

- `mean` and `std` for macro_f1, accuracy, sg_macro_f1
- `n_valid_seeds` (must be 3 for official conclusion)
- Flag if `< 3` → no official winner declaration

**Primary comparison metric:** mean test **image-level Macro F1** ± std (`MODEL_SELECTION_POLICY.md`).

**Secondary:** sg Macro F1, accuracy, params, model size, timing (only if measured under controlled protocol).

---

## 5. Output contract — `colab_artifacts/comparison/`

Planned outputs (Phase CV-8):

| File | Content |
|------|---------|
| `seed_results.csv` | 9 rows (3 models × 3 seeds) |
| `summary_results.json` | Per-model aggregates + metadata |
| `comparison_table.csv` | Model-level summary for reporting |
| `comparison_macro_f1.png` | Bar chart mean ± std |
| `comparison_stability.png` | Per-seed spread |
| `performance_complexity_tradeoff.png` | Macro F1 vs params/size (only if data exists) |

Do **not** emit inference-latency plots unless `timing.json` documents controlled measurement (same hardware, batch size, averaging protocol).

---

## 6. Implementation note

Notebook 04 **does not exist** in repository (2026-07-10). Create in Phase CV-8 after ≥1 model has 3 validated full runs.
