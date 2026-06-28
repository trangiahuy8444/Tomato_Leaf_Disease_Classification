# COLAB_TRAINING_GUIDE_v1_1.md — Training Execution Guide (Environment API Fix)

> **Version:** v1.1  
> **Date:** 2026-06-26  
> **Applies to:** `01_custom_cnn_v1_1.ipynb`, `02_mobilenetv2_v1_1.ipynb`, `03_efficientnetb0_v1_1.ipynb`  
> **Supersedes for Colab execution:** `COLAB_TRAINING_GUIDE_v1.md` (notebooks v1 retained as historical)

---

## What changed in v1.1

**Root cause of the 2026-06-26 smoke failure:**

Notebooks v1 imported `capture_environment` from `src.training_utils`, which exposed a
**no-argument** legacy API. The training loop called the **canonical** API with
`dataset_slug`, `dataset_download_method`, and `split_seed`, causing:

```text
TypeError: capture_environment() got an unexpected keyword argument 'dataset_slug'
```

**Fix in v1.1:**

1. Canonical API lives in `src/reproducibility.capture_environment(...)`.
2. `src/training_utils.py` re-exports the same canonical function (no duplicate implementation).
3. Notebooks v1.1 import from `src.reproducibility` and **validate the signature before training**.
4. Run timestamps use timezone-aware UTC (`datetime.now(timezone.utc)`).
5. Failed smoke runs are marked `INCOMPLETE_SMOKE_RUN` + `NOT_FOR_REPORTING` in `run_log.txt` and `run_metadata.json`.

**Failed smoke run (do not delete, do not report):**

```text
custom_cnn_smoke_seed42_20260626T144907Z
FAILED_SMOKE_ENVIRONMENT_EXPORT
NOT_FOR_REPORTING
```

---

## Prerequisites

Same as v1 — see `COLAB_TRAINING_GUIDE_v1.md` §Prerequisites. Additionally:

- Sync the updated `src/reproducibility.py` and `src/training_utils.py` to Drive.
- Use the **v1_1** notebooks, not the v1 notebooks.

---

## 1. Google Colab Runtime Setup

Same as v1 — GPU required (T4 recommended for smoke).

---

## 2. Early API validation (new in v1.1)

After the import cell runs, you must see:

```text
[reproducibility] Loaded from: .../src/reproducibility.py
[reproducibility] capture_environment signature: (*, dataset_slug: str, dataset_download_method: str, split_seed: int) -> dict
All src modules imported successfully
```

If you see `RuntimeError: Incompatible capture_environment API`, **stop immediately** — your Drive copy of `src/` is stale. Re-sync the project folder.

---

## 3. Execution order (use v1_1 notebooks)

```
Step 1: Smoke  →  01_custom_cnn_v1_1.ipynb      (RUN_MODE="smoke")
Step 2: Smoke  →  02_mobilenetv2_v1_1.ipynb     (RUN_MODE="smoke")
Step 3: Smoke  →  03_efficientnetb0_v1_1.ipynb  (RUN_MODE="smoke")
Step 4: Full   →  01_custom_cnn_v1_1.ipynb      (RUN_MODE="full")   — only after smoke PASS
Step 5: Full   →  02_mobilenetv2_v1_1.ipynb     (RUN_MODE="full")
Step 6: Full   →  03_efficientnetb0_v1_1.ipynb  (RUN_MODE="full")
```

---

## 4. Smoke mode success criteria

A smoke run is **successful** only when ALL required artifacts exist **and**:

- `run_metadata.json`: `"status": "completed"`
- `run_log.txt`: ends with `STATUS=COMPLETED`
- `environment.json` exists with `dataset_slug`, `dataset_download_method`, `split_seed`
- Terminal prints `COMPLETED: <RUN_ID> *** SMOKE — NOT FOR REPORTING ***`

A smoke run is **failed/incomplete** when:

- `run_metadata.json`: `"status": "failed"`
- `run_log.txt`: contains `STATUS=FAILED`, `NOT_FOR_REPORTING=true`, `INCOMPLETE_SMOKE_RUN=true`
- `environment.json` is missing

**Do not delete failed run directories.** They are audit evidence.

---

## 5. Identifying a completed run

Same checklist as v1, plus verify `environment.json` is present and valid JSON.

Required artifacts per seed (full or smoke):

```text
run_metadata.json
environment.json
config.json
training_history.csv
best_checkpoint/
test_predictions_image_level.csv
test_predictions_source_group_level.csv
image_level_metrics.json
source_group_level_metrics.json
classification_report_image_level.csv
classification_report_source_group_level.csv
confusion_matrix_image_level.png
confusion_matrix_source_group_level.png
training_curves.png
model_summary.txt
parameter_count.json
model_size.json
timing.json
run_log.txt
artifact_checksums.json
```

---

## 6. Common issues (updated)

| Issue | Likely Cause | Fix |
|---|---|---|
| `TypeError: capture_environment() got an unexpected keyword argument 'dataset_slug'` | Using v1 notebook or stale `src/training_utils.py` on Drive | Use v1_1 notebook; re-sync `src/` |
| `RuntimeError: Incompatible capture_environment API` | Stale `src/reproducibility.py` on Drive | Re-sync full project to Drive |
| `run_metadata.status == "failed"` + missing `environment.json` | Export step failed after training | Re-run smoke with v1_1 after syncing `src/` |
| Smoke metrics look good but run incomplete | Partial artifact export | Do not report; re-run smoke until `STATUS=COMPLETED` |

---

## 7. Local validation (before Colab)

Run on your machine:

```bash
python scripts/validate_phase_3b1_environment_api.py
```

Expected: `TOTAL: PASS 26  FAIL 0`.

---

## 8. Reporting requirements

Unchanged from v1 — smoke results are **never** reported. Only full-mode artifacts
from completed runs with all required files may be registered in `RESULT_REGISTRY.md`.
