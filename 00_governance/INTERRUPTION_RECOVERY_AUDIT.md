# Interruption Recovery Audit

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Sources:** `src/training_utils.py`, `src/artifact_utils.py`, `src/model_builders.py`, notebooks 01–03 v1_3 Cell 9

---

## 1. Terminology (strict)

| Term | Meaning in this project |
|------|-------------------------|
| **Load best model for inference** | `tf.keras.models.load_model(best_checkpoint/best_model.keras)` → predict on test set |
| **Continue training from model weights** | Re-`compile`, new `model.fit()` starting epoch 0, weights initialized from checkpoint |
| **Exact training resume** | Restore optimizer state, epoch index, callback/early-stopping state, CSV history continuity, LR schedule continuity |

---

## 2. Checkpoint format (measured from code)

`build_callbacks()` → `ModelCheckpoint`:

```python
filepath=str(checkpoint_dir / "best_model.keras")
save_best_only=True
save_weights_only=False  # full model saved
monitor="val_loss"
```

`StageCheckpointManager` maintains:

- `checkpoints/stage1/best_model.keras`
- `checkpoints/finetune/best_model.keras` (TL only)
- `best_checkpoint/best_model.keras` (global best copy)

**Optimizer state:** Saved inside `.keras` file when checkpoint fires, but **not used for resume** by current notebook code.

`load_best_checkpoint()`:

```python
best = tf.keras.models.load_model(str(checkpoint_path))
model.set_weights(best.get_weights())  # weights only — optimizer discarded
```

---

## 3. Interruption scenarios

### 3.1 Disconnect during epoch training

| Artifact state | Recovery |
|----------------|----------|
| No checkpoint yet | **Full restart only** — partial epoch not saved |
| `checkpoints/*/best_model.keras` from prior epoch | **Weights recoverable** for inference; **not exact resume** |

EarlyStopping `restore_best_weights=True` helps in-memory within same session only.

### 3.2 Disconnect after best checkpoint save

| Capability | Supported? |
|------------|:------------:|
| Load weights for inference | ✓ |
| Continue training from weights (new optimizer, epoch 0) | ✓ (manual, not implemented) |
| Exact resume (optimizer + epoch + callbacks) | ✗ |

### 3.3 Disconnect during evaluation

| State | Recovery |
|-------|----------|
| Training complete, `best_checkpoint/` exists, no predictions | Re-run evaluation cell logic from checkpoint — **not automated** in notebook |
| Partial CSV exports | Manual merge risky — prefer re-evaluate from checkpoint |

`C01_POST_RUN_VALIDATION_PROCEDURE.md` Case 2: evaluation resume **not implemented** — default full re-run.

### 3.4 Disconnect during artifact finalization

| State | Recovery |
|-------|----------|
| `mark_run_completed` not called | `run_metadata.status != completed` → `verify_run_artifacts` fails |
| Checkpoints + metrics exist | Operator may manually complete exports + metadata — **manual procedure** |

### 3.5 Disconnect after verification, before download/sync

| Platform | Risk |
|----------|------|
| Colab | `/content/` lost; Drive copy may be incomplete if sync interrupted |
| Kaggle | `/kaggle/working/` lost if Output not saved |

**Mitigation:** Persist after each run completes (see artifact persistence runbook).

---

## 4. Recovery capability matrix

| # | Capability | Today | Mechanism |
|---|------------|:-----:|-----------|
| 1 | Inference recovery only | **YES** | `load_model(best_checkpoint)` |
| 2 | Model weight recovery | **YES** | Same checkpoint files |
| 3 | Exact training resume | **NO** | No `initial_epoch`, no optimizer reload, no callback state |
| 4 | Approximate training continuation | **PARTIAL** | Theoretically possible; not implemented; breaks epoch/history continuity |
| 5 | Full run restart only | **YES** | Default operator policy |

---

## 5. What is NOT persisted across sessions

- Optimizer slot variables (discarded by `set_weights` pattern)
- `ReduceLROnPlateau` internal best/wait state
- `EarlyStopping` wait counter
- `CSVLogger` append continuity (`append=False` on each stage)
- In-flight epoch partial progress

---

## 6. `run_metadata.json` behavior

- Created at run start with `status: running`
- Updated to `completed` or `failed` at end
- **No mid-training checkpoint of metadata epoch index**
- v1_3 does **not** implement `run_status_seed_*.json` from legacy `ARTIFACT_SCHEMA.md`

---

## 7. Verdict

| Question | Answer |
|----------|--------|
| Sufficient for official campaign with full-restart policy? | **YES** |
| Sufficient for exact resume after disconnect? | **NO** |
| Recommended patch? | **RESUME_PATCH_RECOMMENDED** (not required if operator accepts full re-run) |

See `RESUME_DESIGN_PROPOSAL.md` for optional non-scientific recovery enhancements.

---

## 8. Operator policy on interrupt

1. **Do not** register partial runs.
2. Preserve interrupted run directory (timestamped) for audit.
3. Inspect `best_checkpoint/best_model.keras` existence and loadability.
4. If training incomplete → new session, same seed, new `RUN_ID` timestamp (full re-run).
5. If training complete but export failed → re-evaluate from checkpoint (manual) before retraining.
