# CV3A — C01 Preparation Report

> **Phase:** CV-3A — Custom CNN Execution Preparation  
> **Date:** 2026-07-10  
> **Scope:** C01 only (Custom CNN, seed 42, full mode)  
> **Training executed:** **NO** (preparation only)

---

## 1. Executive Summary

Phase CV-3A prepared the official C01 run package for manual Google Colab execution. An **EXECUTION_CONTROL_ONLY** patch adds `SEEDS_TO_RUN = [42]` while preserving the official campaign list `SEEDS = [42, 123, 2026]`. Full-mode safety was re-verified in code paths — no smoke caps remain when `RUN_MODE="full"`. Operator-side checks (GPU, Drive mount, raw dataset, storage) remain mandatory before fit().

**C01 Launch Decision:** `C01_READY_WITH_OPERATOR_CHECKS`

---

## 2. CV-2 Conditions Reviewed

| CV-2 condition | CV-3A response |
|----------------|----------------|
| Set `RUN_MODE="full"` | Notebook Cell 1: `RUN_MODE = "full"` |
| One seed per Colab session | `SEEDS_TO_RUN = [42]` with subset validation |
| No fabricated results | No C01 artifact directory created |
| Canonical manifests only | Preflight + runbook document `v3_1_1_20260626T064606Z` |
| Do not start C02/C03/TL | Scope limited to Notebook 01 C01 prep |

---

## 3. Notebook 01 Pre-C01 State

| Item | State |
|------|-------|
| Notebook | `notebooks/01_custom_cnn_v1_3.ipynb` (12 cells) |
| `RUN_MODE` | `"full"` |
| `SEEDS` (official) | `[42, 123, 2026]` |
| `SEEDS_TO_RUN` (session) | `[42]` |
| Training loop | `for seed in SEEDS_TO_RUN:` (Cell 9) |
| Stale output in Cell 1 | Prior smoke session output may display until re-run — not a config blocker |

---

## 4. Seed Execution Override Decision

**Classification:** `EXECUTION_CONTROL_ONLY`

**Rationale:** CV-2 recommended one seed per Colab session to reduce timeout/OOM risk. Official scientific seed policy unchanged.

**Mechanism:**

```python
SEEDS       = [42, 123, 2026]   # official campaign — unchanged
SEEDS_TO_RUN = [42]              # C01 session subset
# Hard validation: set(SEEDS_TO_RUN) ⊆ set(SEEDS), non-empty
```

**Not altered:** dataset, manifests, split, augmentation, architecture, optimizer, LR, epochs, early stopping, checkpoint selection, evaluation protocol, artifact schema.

---

## 5. Exact Changes Applied

| File | Change |
|------|--------|
| `notebooks/01_custom_cnn_v1_3.ipynb` Cell 1 | Added `SEEDS_TO_RUN`, subset validation, campaign vs session prints; `RUN_MODE="full"` |
| `notebooks/01_custom_cnn_v1_3.ipynb` Cell 9 | `for seed in SEEDS:` → `for seed in SEEDS_TO_RUN:` |
| `documentation/C01_CUSTOM_CNN_FULL_RUNBOOK.md` | Created |
| `00_governance/C01_EXPECTED_ARTIFACT_CHECKLIST.md` | Created |
| `00_governance/C01_POST_RUN_VALIDATION_PROCEDURE.md` | Created |
| `00_governance/CV3A_C01_PREPARATION_REPORT.md` | Created (this file) |
| `CHANGELOG.md` | CV-3A entry |
| `00_governance/DECISION_LOG.md` | CV-3A execution-control decision |

**Not modified:** `src/*.py`, notebooks 02/03, `RESULT_REGISTRY.md` (no placeholder row).

---

## 6. Scientific Configuration Invariance Check

| Domain | Status | Evidence |
|--------|--------|----------|
| Official seeds | ✅ PASS | `SEEDS = [42, 123, 2026]` preserved |
| Manifests | ✅ PASS | No code changes to `data_pipeline.py` |
| Splits | ✅ PASS | `prepare_run_data_splits` unchanged |
| Augmentation | ✅ PASS | `build_augmentation_layer()` unchanged |
| Custom CNN architecture | ✅ PASS | `build_custom_cnn()` unchanged |
| Optimizer / LR | ✅ PASS | Adam 1e-3 via `build_training_config` |
| Epochs (full) | ✅ PASS | `stage1_epochs_max=80` when not smoke |
| Early stopping | ✅ PASS | patience 10 |
| Class weights | ✅ PASS | None for Custom CNN |
| Evaluation | ✅ PASS | Test isolated from `fit()` |
| Artifact schema | ✅ PASS | `REQUIRED_ARTIFACTS` unchanged |

**Verdict:** `PASS`

---

## 7. Full-Mode Safety Check

| Check | Full mode behavior | Status |
|-------|-------------------|--------|
| Train subset cap | `prepare_run_data_splits`: returns full `train_rows` when `run_mode != "smoke"` | ✅ PASS |
| Val subset cap | Full `val_rows` | ✅ PASS |
| Test subset cap | Full `test_rows` (1629) | ✅ PASS |
| Epoch override | 80 max (not 2) | ✅ PASS |
| Step limits | None in `training_utils` | ✅ PASS |
| Reduced batches | `batch_size` from config only; no smoke reduction | ✅ PASS |
| Smoke callbacks | None smoke-specific | ✅ PASS |
| `not_for_reporting` | `False` when `run_mode=="full"` (`artifact_utils.create_run_metadata`) | ✅ PASS |
| Output dir collision | UTC timestamp suffix: `custom_cnn_full_seed42_<ts>/` | ✅ PASS |
| Smoke dir overwrite | Different `run_mode` prefix (`smoke` vs `full`) + timestamp | ✅ PASS |

**Expected Cell 9 print (full):** `Split sizes — train=7596, val=1628, test=1629`

**Verdict:** `PASS`

---

## 8. Canonical Data Preflight Requirements

20-item checklist documented in `documentation/C01_CUSTOM_CNN_FULL_RUNBOOK.md` §11.

**Canonical counts** (from `CANONICAL_EDA_RUN.md` / `src/data_pipeline.py`):

| Split | Rows |
|-------|------|
| train | 7596 |
| val | 1628 |
| test | 1629 |

**Critical failure policy:** If checks 1–11 or 20 fail → **DO NOT TRAIN**.

---

## 9. Colab Path Requirements

| Path | Purpose |
|------|---------|
| `/content/drive/MyDrive/Tomato_Leaf_Disease_Classification/` | `PROJECT_ROOT` |
| `.../colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/` | Canonical manifests |
| `.../raw_dataset/tomato/` | Image files |
| `.../colab_artifacts/custom_cnn/` | C01 output root |

---

## 10. GPU/Environment Requirements

- Colab runtime: **GPU** (T4 or better)
- `tf.config.list_physical_devices('GPU')` must be non-empty before training
- `environment.json` captured at run end (not a preflight blocker)
- Operator confirms Drive storage ≥ 500 MB free

---

## 11. C01 Execution Configuration

| Field | Value |
|-------|-------|
| Run ID | C01 |
| Model | Custom CNN (`custom_cnn`) |
| Seed | 42 |
| `SEEDS_TO_RUN` | `[42]` |
| Official campaign seeds | `[42, 123, 2026]` |
| `RUN_MODE` | `full` |
| Canonical EDA | `v3_1_1_20260626T064606Z` |

---

## 12. Expected Artifact Contract

See `00_governance/C01_EXPECTED_ARTIFACT_CHECKLIST.md` — 21 required artifacts per `artifact_utils.REQUIRED_ARTIFACTS` (Custom CNN; no finetune artifacts).

---

## 13. Post-Run Validation Plan

See `00_governance/C01_POST_RUN_VALIDATION_PROCEDURE.md` — sections A–G; status codes; registry template embedded; no registration until `VALID_OFFICIAL_RUN`.

---

## 14. Failure Recovery Plan

Documented in:

- `documentation/C01_CUSTOM_CNN_FULL_RUNBOOK.md` §18
- `00_governance/C01_POST_RUN_VALIDATION_PROCEDURE.md` §10

Cases 1–5: preserve logs, no registration on failure, no performance-based duplicate selection.

---

## 15. Remaining Conditions

| Condition | Owner |
|-----------|-------|
| Google Drive mounted with full project tree | Operator |
| `raw_dataset/tomato/` present on Drive | Operator |
| GPU runtime selected | Operator |
| Sufficient Drive storage | Operator |
| Re-run Cell 1 to refresh stale smoke output display | Operator |
| Post-run validation after Colab | Operator / local script |

No code-level scientific blocker identified.

---

## 16. C01 Launch Decision

```
C01_READY_WITH_OPERATOR_CHECKS
```

**Reason:** Execution-control patch applied and verified; full-mode code paths confirmed; canonical structure documented. Colab-specific environment checks cannot be validated from Cursor.

---

## 17. Exact Operator Next Action

1. Open `notebooks/01_custom_cnn_v1_3.ipynb` on Google Colab (from Drive).
2. Select **GPU** runtime.
3. Verify Cell 1 prints: `RUN_MODE: full`, `SEEDS_TO_RUN (this session): [42]`.
4. Run all cells through preflight (manifest SHA256 PASS, counts 7596/1628/1629).
5. Allow training to complete; confirm `verify_run_artifacts` PASSED.
6. Execute `C01_POST_RUN_VALIDATION_PROCEDURE.md`.
7. Register in `RESULT_REGISTRY.md` only if `VALID_OFFICIAL_RUN`.

**Do not** start C02 until C01 validation passes.
