# Resume Design Proposal

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Classification:** INTERRUPTION_RECOVERY_ONLY (if implemented)  
> **Status:** Proposal — **not implemented in this phase**

---

## 1. Problem statement

Current v1_3 notebooks save full-model `.keras` checkpoints (`save_weights_only=False`) but **never resume training**. `load_best_checkpoint()` copies weights only, discarding optimizer state. There is no `initial_epoch`, no callback state restore, and no evaluation-only recovery path.

Official campaign can proceed with **full-restart-on-interrupt** policy, but operator time loss is significant for EfficientNet/MobileNetV2 two-stage runs.

---

## 2. Recommended scope (minimal, non-scientific)

Implement **three recovery tiers** without changing scientific protocol:

| Tier | Name | Scope | Scientific impact |
|------|------|-------|-------------------|
| T1 | Evaluation resume | Load `best_checkpoint`, run test export only | None |
| T2 | Stage restart | Restart failed **stage** from stage checkpoint weights | None if stage boundary respected |
| T3 | Exact epoch resume | Restore optimizer + epoch + CSV append | None if faithful restore |

**Priority for implementation:** T1 → T2. Defer T3 unless disconnect rate is high.

---

## 3. T1 — Evaluation resume (recommended first)

### Trigger

- `run_metadata.status == running` or `failed`
- `best_checkpoint/best_model.keras` exists
- Test prediction files missing

### Behavior

```python
def resume_evaluation_only(run_dir: Path, ...):
    model = tf.keras.models.load_model(run_dir / "best_checkpoint/best_model.keras")
    # rebuild test_ds from saved config.json seed + canonical manifests
    # run predict_probabilities + export_* + verify_run_artifacts
    # mark_run_completed
```

### New artifacts

None — fills missing exports in existing RUN_DIR.

### Classification

`INTERRUPTION_RECOVERY_ONLY`

---

## 4. T2 — Stage restart from checkpoint

### Trigger

- Stage 1 completed checkpoint exists
- Fine-tune interrupted before completion

### Behavior

1. Load stage1 checkpoint into new model OR continue finetune model from `checkpoints/finetune/best_model.keras` if exists.
2. Re-`compile` with stage LR from `config.json`.
3. New `model.fit()` with **new** optimizer — document as **approximate continuation** in `run_log.txt`.
4. Do **not** claim exact epoch continuity in metadata.

### Metadata extension (optional)

```json
"recovery_notes": {
  "type": "stage_restart",
  "from_checkpoint": "checkpoints/stage1/best_model.keras",
  "approximate": true
}
```

---

## 5. T3 — Exact training resume (defer)

Requirements:

- Save `{stage}/latest.weights.h5` + `{stage}/optimizer.pkl` or use `tf.keras.callbacks.BackupAndRestore`
- Track `initial_epoch` from `training_history.csv` row count
- Restore `ReduceLROnPlateau` and `EarlyStopping` internal state (custom callback wrapper)
- Append CSVLogger with `append=True` on resume

**Complexity:** High. **Benefit:** Marginal if one-seed-per-session completes within session limits.

**Recommendation:** Defer until empirical disconnect rate justifies effort.

---

## 6. Proposed code touchpoints

| File | Change |
|------|--------|
| `src/training_utils.py` | Add `resume_evaluation_from_checkpoint()` |
| `src/artifact_utils.py` | Add `detect_recoverable_run(run_dir) -> RecoveryPlan` |
| Notebooks Cell 9 | Preflight: if recoverable → branch (operator flag `RECOVERY_MODE`) |

**Notebooks must not auto-resume silently** — operator sets `RECOVERY_MODE = "evaluation_only" | "none"`.

---

## 7. What not to do

- Auto-resume without operator flag
- Overwrite `completed` runs
- Change checkpoint monitor or selection logic
- Use `weights=None` on failed ImageNet download

---

## 8. Verdict linkage

| Verdict | Condition |
|---------|-----------|
| `CURRENT_RECOVERY_SUFFICIENT` | Operator accepts full re-run; T1 not needed urgently |
| `RESUME_PATCH_RECOMMENDED` | **Current** — T1 evaluation resume reduces waste |
| `RESUME_PATCH_REQUIRED_BEFORE_OFFICIAL_RUNS` | Not issued — full restart is painful but feasible |

---

## 9. Implementation estimate

| Tier | Effort | Risk |
|------|--------|------|
| T1 | ~50–80 LOC + notebook branch | Low |
| T2 | ~100 LOC | Medium (operator confusion) |
| T3 | ~200+ LOC | Medium–High |

Recommend implementing **T1 only** in a future CV-3C phase after user approval.
