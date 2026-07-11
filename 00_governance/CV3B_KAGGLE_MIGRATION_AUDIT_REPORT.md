# CV3B — Kaggle Migration Audit Report

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Training executed:** NO  
> **Code patches applied:** NO (audit + documentation only)

---

## 1. Executive summary

Phase CV-3B audited notebooks `01–03 *_v1_3.ipynb` and supporting `src/` modules for Kaggle GPU portability, minimal remote package definition, preprocessing safety, interruption recovery, and 9-run campaign design. The scientific pipeline is **platform-agnostic in logic** but **Colab-path-coupled in configuration**. Kaggle execution is feasible after preflight and Cell 5 path edits. Exact training resume is **not implemented**; evaluation-from-checkpoint recovery is proposed but not built.

---

## 2. Final verdicts

| Decision | Verdict |
|----------|---------|
| Kaggle migration | **KAGGLE_READY_WITH_PREFLIGHT** |
| Interruption recovery | **RESUME_PATCH_RECOMMENDED** |
| Platform policy | **MIXED_PLATFORM_ACCEPTABLE_WITH_CONTROLS** |

---

## 3. Audit checklist (Section 20)

| Item | Status |
|------|:------:|
| Actual imports traced | ✓ |
| File dependencies traced | ✓ |
| Canonical manifests identified | ✓ |
| Manifest path compatibility checked | ✓ |
| Kaggle I/O semantics accounted | ✓ |
| Writable output path defined | ✓ |
| Pretrained weight availability checked | ✓ |
| TF/Keras compatibility considered | ✓ |
| EfficientNet K3 diagnostic designed | ✓ |
| Interruption behavior classified | ✓ |
| Exact vs weights-only distinguished | ✓ |
| Artifact persistence lifecycle defined | ✓ |
| One-run-per-session evaluated | ✓ |
| 9-run order defined | ✓ |
| Platform policy defined | ✓ |
| No scientific config changed | ✓ |
| No training started | ✓ |
| No fake metrics | ✓ |
| No smoke promoted | ✓ |

---

## 4. Minimal package conclusion

**Option B (minimal package)** is safe. Required:

- 3 notebooks + 7 `src/` modules
- 4 manifest files under `v3_1_1_20260626T064606Z/manifests/`
- Image tree matching `relative_path`
- Writable `colab_artifacts/<model>/`

See `documentation/MINIMAL_REMOTE_TRAINING_PACKAGE.md`.

---

## 5. Kaggle portability findings

### Blockers

| ID | Issue | Severity | Fix class |
|----|-------|----------|-----------|
| P1 | Hardcoded `/content/drive/MyDrive/...` in Cell 5 | High | PATH_PORTABILITY_ONLY |
| P1 | NB02/03 default `RUN_MODE="smoke"` | High | EXECUTION_CONTROL_ONLY (operator) |
| P1 | NB02/03 lack `SEEDS_TO_RUN` | High | EXECUTION_CONTROL_ONLY |
| P2 | Kaggle read-only input vs write outputs | Medium | Operator path mapping |
| P2 | Internet required for TL weights | Medium | Enable Internet |

### Non-blockers

- TensorFlow API usage is standard Keras
- GPU detection via `tf.config.list_physical_devices("GPU")` works on Kaggle
- Manifest SHA256 registry is self-contained in Python

---

## 6. Dataset compatibility

Manifest paths `train/Class/file.jpg` align with Kaggle tomatoleaf presplit layout when:

`DATASET_ROOT = /kaggle/input/tomatoleaf`

No manifest regeneration required. See `KAGGLE_DATASET_COMPATIBILITY_AUDIT.md`.

---

## 7. Preprocessing audit

| Model | Double-norm risk | Notes |
|-------|:----------------:|-------|
| Custom CNN | Low | Rescale in model only |
| MobileNetV2 | Low | `preprocess_input` in pipeline |
| EfficientNetB0 | Medium | Requires K3 runtime check (TF version dependent) |

See `KAGGLE_PREPROCESSING_PREFLIGHT.md`.

---

## 8. Interruption recovery audit

| Recovery type | Supported |
|---------------|:---------:|
| Inference from best checkpoint | Yes |
| Weight reload | Yes |
| Exact training resume | No |
| Evaluation-only resume | No (proposed T1) |

Checkpoints save full model but code uses weights-only reload. See `INTERRUPTION_RECOVERY_AUDIT.md`.

---

## 9. Pretrained weights

- `build_mobilenetv2_feature_extraction` and `build_efficientnetb0_feature_extraction` use `weights="imagenet"`.
- **Internet required** on first build per session (Kaggle: enable Internet).
- Cache location: TF/Keras default (`~/.keras/models/`).
- Failure: exception at build — **no fallback permitted**.

---

## 10. Storage evidence

Source: `colab_artifacts/phase3b_smoke_v1_3_inventory_20260627T015322Z.json`

| Model | Smoke total (MB) | Checkpoint (MB) |
|-------|----------------:|----------------:|
| custom_cnn | 11.20 | 10.70 |
| mobilenetv2 | 56.85 | 56.34 |
| efficientnetb0 | 110.39 | 109.87 |

9-run smoke-scale lower bound: **535 MB** (MEASURED extrapolation).  
Full-mode upper bound: **0.7–1.5 GB** (ESTIMATED).

---

## 11. Notebook execution state (2026-07-11)

| Notebook | RUN_MODE | SEEDS_TO_RUN | Loop variable |
|----------|----------|--------------|---------------|
| 01 v1_3 | `full` | `[42]` | `SEEDS_TO_RUN` ✓ |
| 02 v1_3 | `smoke` | missing | `SEEDS` ✗ |
| 03 v1_3 | `smoke` | missing | `SEEDS` ✗ |

---

## 12. Documentation conflicts found

| Doc | Conflict | Resolution |
|-----|----------|------------|
| `colab_artifacts/README.md` | Legacy flat manifest path | Use `eda_runs/v3_1_1_.../manifests/` per notebooks |
| `ARTIFACT_SCHEMA.md` | Flat layout + run_status files | Superseded by `ARTIFACT_SCHEMA_v1_3.md` for execution |
| `src/config.py` MANIFEST_DIRNAME | Does not match v1_3 notebooks | Notebooks hardcode EDA run path — config not used by 01–03 |

---

## 13. Patches not applied (rationale)

| Proposed patch | Why deferred |
|----------------|--------------|
| Platform-detecting Cell 5 | Touches 3 notebooks; CV-3A C01 Colab prep uses Drive defaults |
| SEEDS_TO_RUN on 02/03 | EXECUTION_CONTROL_ONLY — document first; user approval for notebook edit |
| T1 evaluation resume | INTERRUPTION_RECOVERY_ONLY — proposal only |

No `PATH_PORTABILITY_CHANGE_REPORT.md` — no code changes made.

---

## 14. Deliverables index

| # | File |
|---|------|
| 1 | `documentation/MINIMAL_REMOTE_TRAINING_PACKAGE.md` |
| 2 | `00_governance/KAGGLE_DATASET_COMPATIBILITY_AUDIT.md` |
| 3 | `00_governance/KAGGLE_PREPROCESSING_PREFLIGHT.md` |
| 4 | `00_governance/INTERRUPTION_RECOVERY_AUDIT.md` |
| 5 | `documentation/KAGGLE_ARTIFACT_PERSISTENCE_RUNBOOK.md` |
| 6 | `00_governance/OFFICIAL_EXECUTION_PLATFORM_POLICY.md` |
| 7 | `documentation/KAGGLE_9_RUN_CAMPAIGN_PLAN.md` |
| 8 | `00_governance/OFFICIAL_RUN_STATE_MACHINE.md` |
| 9 | `00_governance/CV3B_KAGGLE_MIGRATION_AUDIT_REPORT.md` (this file) |
| 10 | `00_governance/RESUME_DESIGN_PROPOSAL.md` |

---

## 15. Recommended next steps

1. User decision: Colab C01 first vs Kaggle pilot K0–K5 smoke.
2. Apply `SEEDS_TO_RUN` patch to notebooks 02/03 (EXECUTION_CONTROL_ONLY).
3. Apply platform path block to Cell 5 (PATH_PORTABILITY_ONLY) — optional unified patch.
4. Implement T1 evaluation resume (future phase) if interrupt risk is unacceptable.
5. Do **not** start full training until operator confirms preflight.

---

## 16. Scientific invariance

**PASS** — No changes to architecture, split, augmentation, optimizer, LR, epochs, patience, preprocessing code, manifests, or evaluation rules in this phase.
