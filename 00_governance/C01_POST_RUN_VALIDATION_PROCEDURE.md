# C01 — Post-Run Validation Procedure

> **Applies to:** First official Custom CNN full run (C01, seed 42)  
> **Execute:** After Colab training completes and artifacts sync to Drive  
> **Do not register** in `RESULT_REGISTRY.md` until this procedure passes.

---

## 1. Inputs

- Run directory: `colab_artifacts/custom_cnn/custom_cnn_full_seed42_<UTC_TIMESTAMP>/`
- Governance references: `OFFICIAL_RUN_VALIDATION_GATE_CV2.md`, `C01_EXPECTED_ARTIFACT_CHECKLIST.md`
- Helper: `verify_run_artifacts(run_dir, run_mode="full")` from `src/artifact_utils.py`

---

## 2. Status codes

| Status | Meaning |
|--------|---------|
| `VALID_OFFICIAL_RUN` | All sections pass — eligible for registry |
| `INCOMPLETE_RUN` | Training/export interrupted; missing required artifacts |
| `INVALID_RUN` | Wrong mode, smoke, checksum fail, or protocol violation |
| `REQUIRES_MANUAL_REVIEW` | Ambiguous duplicate or anomaly |

---

## 3. Section A — Identity

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| A1 | Model | `run_metadata.model_name == "custom_cnn"` | `INVALID_RUN` |
| A2 | Seed | `run_metadata.seed == 42` | `INVALID_RUN` |
| A3 | Run mode | `run_metadata.run_mode == "full"` | `INVALID_RUN` |
| A4 | Run ID pattern | Matches `custom_cnn_full_seed42_*` | `INVALID_RUN` |
| A5 | Status | `run_metadata.status == "completed"` | `INCOMPLETE_RUN` |

---

## 4. Section B — Data provenance

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| B1 | Canonical EDA | `canonical_eda_run_id == "v3_1_1_20260626T064606Z"` | `INVALID_RUN` |
| B2 | Manifest hashes | Notebook log or `artifact_checksums.json` reflects canonical SHA256 (train/val/test) | `INVALID_RUN` |
| B3 | Config split counts | `config.json` or notebook log: train=7596, val=1628, test=1629 | `INVALID_RUN` |
| B4 | Class count | 10 classes in `class_mapping` / metrics | `INVALID_RUN` |

**Canonical SHA256** (from `src/data_pipeline.py`):

- `train_manifest.csv`: `467174f686e52cc95c5c0521f0afbbeecfacf0b4d80d16294777bb5b189063a7`
- `val_manifest.csv`: `d26eba25007962b266709c0ebd67808332ab801f5b3a98d9c172b16c1ccd5338`
- `test_manifest.csv`: `b2522508995fb193c10744a1c0c8168f9d594f8ab9099c3e8ce0e251e2638538`

---

## 5. Section C — Training artifacts

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| C1 | History | `training_history.csv` readable; loss/val_loss columns present | `INCOMPLETE_RUN` |
| C2 | Checkpoint | `best_checkpoint/best_model.keras` exists, size > 0 | `INCOMPLETE_RUN` |
| C3 | Selection | `checkpoint_selection.json` has `selected_stage` (expect `stage1` for Custom CNN) | `INCOMPLETE_RUN` |
| C4 | Curves | `training_curves.png` exists | `INCOMPLETE_RUN` |
| C5 | Parameter count | `parameter_count.json` valid | `INCOMPLETE_RUN` |

---

## 6. Section D — Prediction integrity (image-level)

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| D1 | File exists | `test_predictions_image_level.csv` | `INCOMPLETE_RUN` |
| D2 | Row count | Exactly **1629** data rows (excluding header) | `INVALID_RUN` |
| D3 | Unique IDs | No duplicate `image_id` | `INVALID_RUN` |
| D4 | Label validity | `true_label`, `pred_label` ∈ [0, 9] | `INVALID_RUN` |
| D5 | Probability columns | All 10 class probability columns present | `INVALID_RUN` |
| D6 | Probability sums | Each row sums to 1.0 ± 0.01 | `INVALID_RUN` |

---

## 7. Section E — Source-group integrity

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| E1 | File exists | `test_predictions_source_group_level.csv` | `INCOMPLETE_RUN` |
| E2 | Row count | ≤ **1481** groups (`NUM_TEST_SOURCE_GROUPS`) | `REQUIRES_MANUAL_REVIEW` if exceeded |
| E3 | Aggregation | SG predictions consistent with image-level majority/mean policy used in notebook | `REQUIRES_MANUAL_REVIEW` if mismatch |

---

## 8. Section F — Metrics

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| F1 | Image metrics JSON | `image_level_metrics.json` readable | `INCOMPLETE_RUN` |
| F2 | SG metrics JSON | `source_group_level_metrics.json` readable | `INCOMPLETE_RUN` |
| F3 | Finite values | `accuracy`, `macro_f1`, SG `macro_f1` are finite floats | `INVALID_RUN` |
| F4 | Consistency | Recomputed accuracy from predictions matches JSON within tolerance (e.g. 1e-4) if script run | `REQUIRES_MANUAL_REVIEW` on large drift |
| F5 | Classification reports | Both CSVs present | `INCOMPLETE_RUN` |
| F6 | Confusion matrices | Both PNGs present | `INCOMPLETE_RUN` |

---

## 9. Section G — Reporting eligibility

| # | Check | Pass criterion | Fail → |
|---|-------|----------------|--------|
| G1 | not_for_reporting | `false` in `run_metadata.json`, `image_level_metrics.json`, `source_group_level_metrics.json` | `INVALID_RUN` |
| G2 | Run log | `run_log.txt` ends with `STATUS=COMPLETED` | `INCOMPLETE_RUN` |
| G3 | Artifact verification | `verify_run_artifacts(run_dir, "full")` raises no error | `INCOMPLETE_RUN` |
| G4 | Checksums | Re-hash files in `artifact_checksums.json`; all match | `INVALID_RUN` |
| G5 | Environment | `environment.json` present | `INCOMPLETE_RUN` |
| G6 | Timing | `timing.json` present | `INCOMPLETE_RUN` |

---

## 10. Failure policy (C01-specific)

### CASE 1 — Training fails before checkpoint

- **Action:** Preserve `run_log.txt` and partial dir; mark `INCOMPLETE_RUN`; **do not register**; rerun same config (new timestamp directory).

### CASE 2 — Fails after checkpoint, before test evaluation

- **Action:** Inspect `best_checkpoint/` and `checkpoint_selection.json`; evaluation resume is **not implemented** in notebook — default: full re-run with same `SEEDS_TO_RUN=[42]`; preserve failed dir for audit.

### CASE 3 — Test completes, export fails

- **Action:** If predictions/metrics exist in memory or partial files, attempt manual export from checkpoint; do not retrain without documenting in `DECISION_LOG.md`.

### CASE 4 — Drive disconnect

- **Action:** Compare `/content/` vs Drive copies; **do not merge** directories blindly; validate checksums on the copy used for registration.

### CASE 5 — Duplicate C01 directories

- **Action:** Never select by test Macro F1; prefer earliest `VALID_OFFICIAL_RUN` with complete checksums; flag `REQUIRES_MANUAL_REVIEW` if two equally valid candidates; log in `DECISION_LOG.md`.

---

## 11. Execution steps

```text
1. Locate run directory on Drive
2. Run verify_run_artifacts(run_dir, "full")
3. Walk sections A–G above; record pass/fail per row
4. Assign single status code
5. If VALID_OFFICIAL_RUN → fill registry template (§12)
6. If not valid → do NOT append to RESULT_REGISTRY.md scientific table
```

---

## 12. Registry entry template

Fill only when status = `VALID_OFFICIAL_RUN`:

```markdown
| C01 | Custom CNN | 42 | full | `<RUN_DIR_PATH>` | VALID_OFFICIAL_RUN | `<acc>` | `<img_macro_f1>` | `<sg_macro_f1>` | stage1 | PASS |
```

Read metrics from:

- `image_level_metrics.json` → `accuracy`, `macro_f1`
- `source_group_level_metrics.json` → `macro_f1`
- `checkpoint_selection.json` → `selected_stage`

---

## 13. Registration gate

```text
Colab C01 complete → artifact sync → this procedure → VALID_OFFICIAL_RUN → RESULT_REGISTRY.md
```

**Never register** placeholder or unvalidated rows.
