# ARTIFACT_SCHEMA_v1_3.md — Per-run directory layout (notebooks *_v1_3)

> **Created:** 2026-07-10 (Phase CV-1)  
> **Applies to:** `01_custom_cnn_v1_3.ipynb`, `02_mobilenetv2_v1_3.ipynb`,
> `03_efficientnetb0_v1_3.ipynb`  
> **Supersedes for execution:** flat-file layout in `ARTIFACT_SCHEMA.md` (historical)  
> **Does not delete:** `ARTIFACT_SCHEMA.md` — retained for traceability.

---

## 1. Relationship to ARTIFACT_SCHEMA.md (v0 / flat)

| Aspect | `ARTIFACT_SCHEMA.md` (pre-v1_3) | `ARTIFACT_SCHEMA_v1_3.md` (this file) |
|---|---|---|
| Notebook versions | v1, v1_1, v1_2 design intent | **v1_3 actual implementation** |
| Directory layout | Flat files under `colab_artifacts/<model>/` with `_seed_{N}` suffix | **Per-run subdirectory** with timestamp |
| `seed_results.csv` | Described at model root | **Not produced by v1_3 notebooks** — see §4 aggregation layer |
| `run_status_seed_{N}.json` | Described | Replaced by per-run `run_metadata.json` |
| Status | Historical reference | **Canonical for official experiments** |

---

## 2. Per-run directory layout

### 2.1 Naming convention

```text
colab_artifacts/<model_name>/
└── <model_name>_<run_mode>_seed<seed>_<UTC_timestamp>/
    ├── run_metadata.json
    ├── run_log.txt
    ├── config.json
    ├── environment.json
    ├── parameter_count.json
    ├── model_summary_stage1.txt
    ├── model_summary_finetune.txt          # transfer models only
    ├── checkpoint_selection.json
    ├── checkpoints/
    │   ├── stage1/best_model.keras
    │   └── finetune/best_model.keras       # transfer models only
    ├── best_checkpoint/best_model.keras    # global best across stages
    ├── training_history.csv
    ├── training_history_finetune.csv       # transfer models only
    ├── training_curves.png
    ├── test_predictions_image_level.csv
    ├── test_predictions_source_group_level.csv
    ├── image_level_metrics.json
    ├── source_group_level_metrics.json
    ├── classification_report_image_level.csv
    ├── classification_report_source_group_level.csv
    ├── confusion_matrix_image_level.png
    ├── confusion_matrix_source_group_level.png
    ├── model_size.json
    ├── timing.json
    └── artifact_checksums.json
```

Where `<model_name>` ∈ `{custom_cnn, mobilenetv2, efficientnetb0}`.

### 2.2 `run_metadata.json` (required fields)

```json
{
  "run_id": "<model>_<run_mode>_seed<N>_<timestamp>",
  "model_name": "custom_cnn | mobilenetv2 | efficientnetb0",
  "seed": 42,
  "run_mode": "smoke | full",
  "canonical_eda_run_id": "v3_1_1_20260626T064606Z",
  "status": "running | completed | failed",
  "not_for_reporting": true,
  "started_at_utc": "...",
  "completed_at_utc": "...",
  "config": { }
}
```

Rules:

* `not_for_reporting: true` when `run_mode == "smoke"`.
* `status: "completed"` required before artifact counts as pipeline-valid.
* Full-mode completed runs with `not_for_reporting: false` are candidates for
  `RESULT_REGISTRY.md` scientific registration.

### 2.3 `image_level_metrics.json` (required fields for reporting)

| Field | Type | Notes |
|---|---|---|
| `accuracy` | float | |
| `macro_precision`, `macro_recall`, `macro_f1` | float | Primary comparison via `MODEL_SELECTION_POLICY` |
| `weighted_precision`, `weighted_recall`, `weighted_f1` | float | Secondary |
| `per_class` | object | 10 classes |
| `confusion_matrix` | int[][] | 10×10 |
| `not_for_reporting` | bool | Must be `false` for scientific use |
| `run_mode` | string | Must be `"full"` for scientific use |

### 2.4 Verification

`src/artifact_utils.verify_run_artifacts(run_dir)` enforces file presence.
Called at end of each notebook training loop cell.

---

## 3. Smoke vs full mode

| Property | Smoke | Full |
|---|---|---|
| `run_mode` in config | `"smoke"` | `"full"` |
| `not_for_reporting` | `true` | `false` |
| Data subset | Stratified subset + group-aware test subset | Full canonical manifests |
| Epochs | 2 per stage | Up to protocol max with early stopping |
| Scientific reporting | **PROHIBITED** | Allowed after registry audit |

---

## 4. Future aggregation layer (NOT implemented in CV-1)

The v1_3 notebooks produce **per-run directories**. Aggregation into
model-level summaries is a **separate step** (Phase CV-4 / CV-8), not part
of the training notebook.

### 4.1 Target outputs (per model, after all 3 full seeds complete)

Written to `colab_artifacts/<model_name>/` (model root, not inside run dirs):

| File | Description |
|---|---|
| `seed_results.csv` | One row per seed with key metrics + path to source run dir |
| `summary_results.json` | Mean ± std across 3 seeds |

### 4.2 `seed_results.csv` schema (planned)

| Column | Description |
|---|---|
| `model_name` | e.g. `custom_cnn` |
| `seed` | 42, 123, or 2026 |
| `run_id` | Source run directory name |
| `run_dir` | Relative path to per-run directory |
| `test_macro_f1` | Image-level macro F1 (primary) |
| `test_accuracy` | Image-level accuracy (secondary) |
| `test_macro_precision` | |
| `test_macro_recall` | |
| `sg_test_macro_f1` | Source-group-level macro F1 |
| `total_params` | From `parameter_count.json` |
| `model_size_mb` | From `model_size.json` |
| `total_elapsed_seconds` | From `timing.json` |

### 4.3 `summary_results.json` schema (planned)

```json
{
  "model_name": "custom_cnn",
  "num_seeds": 3,
  "seeds": [42, 123, 2026],
  "primary_metric": "test_macro_f1",
  "test_macro_f1_mean": null,
  "test_macro_f1_std": null,
  "test_accuracy_mean": null,
  "test_accuracy_std": null,
  "source_run_dirs": ["...", "...", "..."],
  "aggregated_at_utc": null
}
```

### 4.4 Comparison layer (Phase CV-8)

`colab_artifacts/comparison/` will read three `summary_results.json` files
(one per model) and produce cross-model tables. Implementation deferred to
`04_model_comparison.ipynb` — **not created in CV-1**.

---

## 5. Version history

| Date | Change |
|---|---|
| 2026-07-10 | Created (CV-1) — documents actual v1_3 per-run layout; defines planned aggregation |
