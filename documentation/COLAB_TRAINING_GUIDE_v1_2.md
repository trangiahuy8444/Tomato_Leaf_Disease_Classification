# COLAB_TRAINING_GUIDE_v1_2.md — Training Guide (Smoke Evaluation + Stage Config Fix)

> **Version:** v1.2  
> **Date:** 2026-06-26  
> **Applies to:** `01_custom_cnn_v1_2.ipynb`, `02_mobilenetv2_v1_2.ipynb`, `03_efficientnetb0_v1_2.ipynb`  
> **Supersedes for Colab execution:** `COLAB_TRAINING_GUIDE_v1_1.md`

---

## What changed in v1.2 (Phase 3B.2)

Independent audit of `phase3b_smoke_artifacts_20260626T154137Z.zip` (SHA256
`91a2a66bf425a3bf1e1f6cc127598d352eedf3519321de9605bd6af47e1c99c9`):

```text
SMOKE ARTIFACT INTEGRITY: PASS
PIPELINE EXECUTION: PASS
READINESS FOR FULL TRAINING: CONDITIONAL
```

**Fixes applied:**

| Issue | Problem | Fix |
|---|---|---|
| A | `source_group_level_metrics.json` reported `num_test_images=1629` while smoke had 50 test rows | Metrics now use actual evaluated image count |
| B | All smoke source groups had `source_group_size=1` — mean aggregation untested | Test smoke subset selects **source groups** and includes **all** images per group; requires ≥1 multi-image group |
| C | Transfer smoke runs used `finetune_epochs=20` despite `epochs_max=2` | Explicit `stage1_epochs_max` / `finetune_epochs_max` in config; smoke finetune ≤ 2 |

**Prior smoke bundle status:**

```text
TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED
NOT_FOR_REPORTING
```

Do not report metrics from v1/v1.1 smoke runs or the 2026-06-26 bundle above.

---

## Notebooks to use

```text
01_custom_cnn_v1_2.ipynb
02_mobilenetv2_v1_2.ipynb
03_efficientnetb0_v1_2.ipynb
```

Sync updated `src/` modules to Drive before running.

---

## Smoke test execution order

```
Step 1: 01_custom_cnn_v1_2.ipynb       RUN_MODE="smoke"
Step 2: 02_mobilenetv2_v1_2.ipynb      RUN_MODE="smoke"
Step 3: 03_efficientnetb0_v1_2.ipynb    RUN_MODE="smoke"
```

Only after all three smoke runs complete with `STATUS=COMPLETED` may you switch to `RUN_MODE="full"`.

---

## Smoke success criteria (v1.2)

1. Import cell prints compatible `capture_environment` signature.
2. Split print shows test rows may exceed `SMOKE_TEST_SOURCE_GROUPS` (groups include all images).
3. At least one source group in test predictions has `source_group_size > 1`.
4. `image_level_metrics.json` → `num_test_images` equals rows in `test_predictions_image_level.csv`.
5. `source_group_level_metrics.json` → `num_test_images` matches image CSV row count (not 1629).
6. `source_group_level_metrics.json` → `num_test_source_groups` matches source-group CSV rows.
7. `config.json` contains stage-specific fields (`stage1_epochs_max`, `finetune_epochs_max`, …).
8. Transfer models: `finetune_epochs_max <= 2` in smoke `config.json`.

---

## Stage config fields (recorded in config.json)

```text
stage1_epochs_max
finetune_epochs_max          (transfer models only)
stage1_learning_rate
finetune_learning_rate       (transfer models only)
fine_tune_at
pretrained_weights
checkpoint_monitor
early_stopping_monitor
```

**Smoke:** stage1=2, finetune=2 (transfer).  
**Full:** per `TRAINING_PROTOCOL_v1.md` (Custom CNN stage1=80; transfer stage1=30, finetune=30).

---

## Local validation before Colab

```bash
.venv/bin/python scripts/validate_phase_3b2_smoke_patch.py
```

Expected: all tests PASS.

---

## Full training

**Not started.** Do not run `RUN_MODE="full"` until v1.2 smoke passes for all three models.
