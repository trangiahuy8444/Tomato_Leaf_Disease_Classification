# COLAB_TRAINING_GUIDE_v1_3.md — Pre-Full Protocol Patch

> **Version:** v1.3  
> **Date:** 2026-06-26  
> **Applies to:** `01_custom_cnn_v1_3.ipynb`, `02_mobilenetv2_v1_3.ipynb`, `03_efficientnetb0_v1_3.ipynb`  
> **Supersedes for Colab execution:** `COLAB_TRAINING_GUIDE_v1_2.md`

---

## What changed in v1.3 (Phase 3B.3)

Independent audit of `phase3b_smoke_v1_2_artifacts_20260626T163910Z.zip` (SHA256
`6a6f32a7cf0f38a725c2a946df07567424523abb7af80edf0ac7542749ae958e`):

```text
ISSUES A–C: PASS
SMOKE PIPELINE: PASS
FULL TRAINING: HOLD FOR TWO PRE-FULL FIXES
```

**Fixes applied:**

| Issue | Problem | Fix |
|---|---|---|
| D | Notebooks recorded `early_stopping_patience=15` while `TRAINING_PROTOCOL_v1.md` §8 specifies **10** | All configs and notebooks use `PATIENCE_EARLY_STOP = 10`; runtime guard against protocol drift |
| E | Transfer models reported only frozen stage-1 trainable count (~12,810) | Stage-specific `parameter_count.json` schema; `model_summary_stage1.txt` + `model_summary_finetune.txt` |
| Checkpoint | Fine-tune callbacks could overwrite a better stage-1 checkpoint | Per-stage checkpoint dirs + `StageCheckpointManager` selects global best by minimum `val_loss` |

**Prior smoke bundle status (v1_2):**

```text
TECHNICAL_SMOKE_PASS_WITH_FIXES_REQUIRED
NOT_FOR_REPORTING
```

Do not report metrics from v1/v1_1/v1_2 smoke runs.

---

## Notebooks to use

```text
01_custom_cnn_v1_3.ipynb
02_mobilenetv2_v1_3.ipynb
03_efficientnetb0_v1_3.ipynb
```

Sync updated `src/` modules to Drive before running.

---

## Smoke test execution order

```
Step 1: 01_custom_cnn_v1_3.ipynb       RUN_MODE="smoke"
Step 2: 02_mobilenetv2_v1_3.ipynb      RUN_MODE="smoke"
Step 3: 03_efficientnetb0_v1_3.ipynb    RUN_MODE="smoke"
```

Only after all three v1.3 smoke runs complete with `STATUS=COMPLETED` may you switch to `RUN_MODE="full"`.

---

## Smoke success criteria (v1.3)

1. Import cell prints compatible `capture_environment` signature.
2. Config cell prints `early_stopping_patience=10 (registered protocol)`.
3. `config.json` → `early_stopping_patience` equals **10**.
4. `parameter_count.json` includes stage-specific fields (see schema below).
5. Transfer models: `finetune_trainable_params` > `stage1_trainable_params`.
6. `model_summary_stage1.txt` exists for all models; transfer models also export `model_summary_finetune.txt`.
7. `checkpoint_selection.json` records `selected_stage` and both stage best val_loss values.
8. `best_checkpoint/best_model.keras` corresponds to the globally best stage (not merely the last stage).
9. Issues A–C criteria from v1.2 still apply (test image counts, multi-image source groups, stage epoch caps).

---

## parameter_count.json schema

```json
{
  "model_name": "...",
  "total_params": 0,
  "stage1_trainable_params": 0,
  "stage1_non_trainable_params": 0,
  "finetune_trainable_params": 0,
  "finetune_non_trainable_params": 0
}
```

Custom CNN: `finetune_*` fields are `null`. Transfer models: both stages populated from live Keras weight counts.

---

## Checkpoint layout

```text
checkpoints/stage1/best_model.keras
checkpoints/finetune/best_model.keras   (transfer models only)
best_checkpoint/best_model.keras        (global winner copied here)
checkpoint_selection.json
```

---

## Local validation before Colab

```bash
.venv/bin/python scripts/validate_phase_3b3_pre_full_patch.py
```

Expected: all tests PASS. No training or ImageNet download runs locally.

---

## Full training

**Not started.** Do not run `RUN_MODE="full"` until v1.3 short transfer smoke verification passes for all three models.
