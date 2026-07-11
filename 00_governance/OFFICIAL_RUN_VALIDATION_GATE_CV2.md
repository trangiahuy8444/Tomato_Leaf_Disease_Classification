# OFFICIAL_RUN_VALIDATION_GATE_CV2.md

> **Phase:** CV-2  
> **Date:** 2026-07-10  
> **Applies to:** Each of 9 official full-mode runs

---

## Status codes

| Status | Meaning |
|--------|---------|
| `VALID_OFFICIAL_RUN` | All gates pass — eligible for `RESULT_REGISTRY` |
| `INCOMPLETE_RUN` | Training/export interrupted |
| `INVALID_RUN` | Wrong mode, smoke, checksum fail, or protocol violation |
| `REQUIRES_MANUAL_REVIEW` | Ambiguous duplicate or anomaly |

---

## Per-run checklist (30 items)

| # | Check | Pass criterion |
|---|-------|----------------|
| 1 | Directory exists | `colab_artifacts/<model>/<run_id>/` present on Drive |
| 2 | Run mode | `run_metadata.run_mode == "full"` |
| 3 | Model | `model_name` matches notebook |
| 4 | Seed | `seed` ∈ {42, 123, 2026} matches plan |
| 5 | Canonical EDA | `canonical_eda_run_id == v3_1_1_20260626T064606Z` |
| 6 | Manifest hashes | Startup SHA256 matched (logged in notebook) |
| 7 | Config saved | `config.json` readable |
| 8 | Environment saved | `environment.json` readable |
| 9 | Training history | `training_history.csv` exists, no abnormal NaN |
| 10 | Finetune history | `training_history_finetune.csv` for TL models |
| 11 | Checkpoint file | `best_checkpoint/best_model.keras` exists |
| 12 | Checkpoint selection | `checkpoint_selection.json` with `selected_stage` |
| 13 | Image predictions | `test_predictions_image_level.csv` exists |
| 14 | SG predictions | `test_predictions_source_group_level.csv` exists |
| 15 | Image metrics | `image_level_metrics.json` |
| 16 | SG metrics | `source_group_level_metrics.json` |
| 17 | Classification reports | Both image + SG CSVs |
| 18 | Confusion matrices | Both PNGs |
| 19 | Parameter count | `parameter_count.json` |
| 20 | Model size | `model_size.json` |
| 21 | Timing | `timing.json` |
| 22 | Checksums | `artifact_checksums.json` re-verified |
| 23 | Not for reporting | `not_for_reporting == false` everywhere |
| 24 | No failure marker | `run_log.txt` ends `STATUS=COMPLETED`; `status != failed` |
| 25 | Test row count | Image predictions = **1629** rows |
| 26 | SG count plausible | SG rows ≤ 1481 groups; aggregation consistent |
| 27 | Probability columns | All class prob columns present |
| 28 | Prob sums | Rows sum to 1.0 ± 0.01 |
| 29 | Label range | Predictions in [0, 9] |
| 30 | No duplicate image IDs | Unique `image_id` in predictions |

**Automated helper:** `verify_run_artifacts(run_dir, run_mode="full")` in `src/artifact_utils.py` covers file presence; manual/script checks needed for rows 25–30.

---

## Registration gate

Only `VALID_OFFICIAL_RUN` → append row in `RESULT_REGISTRY.md` scientific table.

Sequence:

```text
training complete → export complete → checksum verify → this gate → registry entry
```

---

## Duplicate run policy

If two `full` directories exist for same model+seed:

1. Do **not** pick by test Macro F1.
2. Compare `started_at_utc`, validation status, checksum integrity.
3. Mark older/incomplete as `INVALID_RUN` or archive.
4. Log decision in `DECISION_LOG.md`.
