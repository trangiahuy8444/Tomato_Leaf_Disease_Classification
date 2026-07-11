# FULL_EXPERIMENT_READINESS_AUDIT_CV2.md

> **Phase:** CV-2 — Full Experiment Readiness Audit  
> **Date:** 2026-07-10  
> **Auditor:** Cursor (evidence-based, read-only)  
> **Decision:** **CONDITIONAL_GO** (see §25)

---

## 1. Executive Summary

The repository is **technically ready** for 9 official full-mode experiments (3 models × 3 seeds) subject to **operator pre-flight actions** and **one Colab-specific verification** for EfficientNetB0 preprocessing.

| Item | Status |
|------|--------|
| Canonical manifests | ✅ Verified paths + SHA256 registry |
| Notebooks 01–03 v1_3 | ✅ PASS_WITH_CONDITIONS each |
| Smoke v1.3 | ✅ 9/9 technical PASS (`NOT_FOR_REPORTING`) |
| Full-mode runs executed | ❌ None |
| Notebook 04 / 05 | ❌ Not implemented (contracts defined) |
| Scientific results | ❌ None registered |

**No full training was executed during this audit.**

---

## 2. Authoritative Sources Reviewed

- `PROJECT_STATUS.md`, `CHANGELOG.md`, `README.md`
- `00_governance/CV_PROJECT_SCOPE.md`, `CANONICAL_EDA_RUN.md`
- `TRAINING_PROTOCOL_v1.md`, `EVALUATION_PROTOCOL_v1.md`, `MODEL_SELECTION_POLICY.md`
- `RESULT_REGISTRY.md`, `DECISION_LOG.md`
- `ARTIFACT_SCHEMA.md`, `ARTIFACT_SCHEMA_v1_3.md`
- `PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md`
- `SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md`
- `documentation/COLAB_TRAINING_GUIDE_v1_3.md`
- `documentation/LOCAL_GPU_FULL_TRAINING_GUIDE.md` (exists; project policy: training on Colab only)
- `src/config.py`, `data_pipeline.py`, `model_builders.py`, `training_utils.py`, `evaluation_utils.py`, `artifact_utils.py`, `reproducibility.py`
- Notebooks `01–03 *_v1_3.ipynb` (cell-level trace)

---

## 3. Notebook Inventory

| Notebook | Version | Status | Full-mode ready |
|----------|---------|--------|-----------------|
| `01_custom_cnn_v1_3.ipynb` | v1.3 | Canonical | PASS_WITH_CONDITIONS |
| `02_mobilenetv2_v1_3.ipynb` | v1.3 | Canonical | PASS_WITH_CONDITIONS |
| `03_efficientnetb0_v1_3.ipynb` | v1.3 | Canonical | PASS_WITH_CONDITIONS |
| `04_model_comparison.ipynb` | — | **Missing** | N/A (contract CV2) |
| `05_inference_demo.ipynb` | — | **Missing** | N/A (contract CV2) |

Older notebooks (`*_v1_2`, `*_v1_1`, non-versioned) must **not** be used.

---

## 4. Notebook 01 Audit — Custom CNN

**Verdict: PASS_WITH_CONDITIONS**

| Area | Result | Evidence |
|------|--------|----------|
| Manifest + SHA256 | PASS | `v3_1_1_20260626T064606Z`; `verify_manifest_sha256()` Cell 7 |
| Full-mode data | PASS | `prepare_run_data_splits` returns full rows when `run_mode!="smoke"` |
| Smoke caps in full | PASS | `stage1_epochs_max`: 2 smoke / 80 full (`training_utils.build_training_config`) |
| Seeds | PASS | `[42,123,2026]`; `set_global_seed(seed)` per iteration |
| Augmentation | PASS | Train only via `build_augmentation_layer()` |
| Preprocessing | PASS | `preprocess_fn=None`; Rescaling in model |
| Architecture | PASS | Matches `TRAINING_PROTOCOL_v1.md` §9 / `build_custom_cnn()` |
| Training config | PASS | Adam 1e-3, patience 10, no class weights |
| Checkpoint | PASS | `StageCheckpointManager(two_stage=False)`; `load_best_checkpoint` before test |
| Test isolation | PASS | Test not in `fit()`; callbacks monitor `val_loss` only |
| Artifacts | PASS | Matches `ARTIFACT_SCHEMA_v1_3.md` |
| **Condition** | Operator | Set `RUN_MODE="full"`; 1 seed/session recommended |

---

## 5. Notebook 02 Audit — MobileNetV2

**Verdict: PASS_WITH_CONDITIONS**

| Area | Result | Evidence |
|------|--------|----------|
| TL stage 1/2 | PASS | Frozen backbone → fine-tune last **50** layers (`fine_tune_at=50`) |
| Preprocess order | PASS | decode → resize → `preprocess_input` → batch → augment (train) |
| Global checkpoint | PASS | `finalize_global_checkpoint(two_stage=True)` |
| BN policy | ⚠️ | Forward `training=False`; BN weights may stay trainable — document or freeze |
| **Condition** | Docs | Cell 0 markdown stale (30 layers / 1e-4) |
| **Condition** | Runtime | 1 seed per Colab session for full mode |

Smoke: 3/3 PASS (`SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` §3.2).

---

## 6. Notebook 03 Audit — EfficientNetB0

**Verdict: PASS_WITH_CONDITIONS**

| Area | Result | Evidence |
|------|--------|----------|
| Fine-tune | PASS | `fine_tune_at="all"`; BN `trainable=False` in `unfreeze_efficientnetb0_all` |
| Preprocessing | ⚠️ **PRE-FLIGHT** | `preprocess_input` + possible internal EfficientNet Rescaling (TF-version dependent) |
| Global checkpoint | PASS | Same as MobileNetV2 |
| Memory risk | ⚠️ | Full backbone fine-tune, batch 32 — highest OOM risk |
| **Condition** | Mandatory | Colab normalization diagnostic before first full run |
| **Condition** | Docs | Stale Cell 0 markdown |

Smoke: 3/3 PASS (`SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md` §3.3).

---

## 7. Notebook 04 Status

**Not implemented.** Design contract: `00_governance/MODEL_COMPARISON_INPUT_CONTRACT_CV2.md`.

---

## 8. Notebook 05 Status

**Not implemented.** Design contract: `00_governance/INFERENCE_DEMO_CONTRACT_CV2.md`.

---

## 9. Cross-Notebook Consistency

See `00_governance/CROSS_NOTEBOOK_CONSISTENCY_AUDIT_CV2.md`.

No **UNINTENDED_EXPERIMENTAL_DRIFT** in manifests, seeds, augmentation, or test isolation.

---

## 10. Canonical Data and Manifest Verification

| Field | Value | Source |
|-------|-------|--------|
| Run ID | `v3_1_1_20260626T064606Z` | `CANONICAL_EDA_RUN.md` |
| Train / val / test | 7596 / 1628 / 1629 | `split_summary.json` |
| Total images | 10,853 | Canonical |
| Excluded duplicates | 147 | Canonical |
| Source groups | 9,822 | Canonical |
| Leakage | 0 crossings, PASS | `split_validation_report.json` |
| SHA256 | Registry in `data_pipeline.CANONICAL_MANIFEST_SHA256` | Verified at notebook startup |

**No V2 manifest paths** in v1_3 notebooks.

---

## 11. Preprocessing and Augmentation Verification

| Model | Pipeline | Protocol §12 |
|-------|----------|--------------|
| Custom CNN | Augment on [0,255] → Rescale in model | ✅ |
| MobileNetV2 | `preprocess_input` before augment | ✅ |
| EfficientNetB0 | `preprocess_input` before augment | ⚠️ Verify no double scale on Colab TF |

Augmentation: flip, ±10° rot, ±5% shift, ±10% zoom, ±10% contrast — train only (`TRAINING_PROTOCOL_v1.md` §6).

---

## 12. Seed Isolation Verification

Per seed iteration: new `RUN_ID`, `RUN_DIR`, model build, datasets, `set_global_seed(seed)`. No checkpoint carryover between seeds. **PASS.**

---

## 13. Checkpoint Selection Verification

- Monitor: `val_loss` only
- TL: per-stage dirs + global best via `select_global_best_checkpoint_stage`
- Test eval after `load_best_checkpoint` — **PASS**

---

## 14. Test Isolation Verification

Test not used in `fit()`, callbacks, or checkpoint selection. Single predict pass post-checkpoint. **PASS.**

---

## 15. Artifact Contract Verification

`artifact_utils.REQUIRED_ARTIFACTS` + TL extras align with `ARTIFACT_SCHEMA_v1_3.md`. `verify_run_artifacts()` called at notebook end. Smoke v1.3 bundle (~161 MB) confirms feasible artifact sizes.

---

## 16. Colab Path and Persistence Verification

Outputs under `colab_artifacts/<model>/` on Drive. Timestamped run dirs prevent overwrite. See `documentation/COLAB_FULL_EXPERIMENT_EXECUTION_PLAN_CV2.md`.

---

## 17. 9-Run Execution Matrix

| ID | Notebook | Model | Seed | Output pattern |
|----|----------|-------|------|----------------|
| C01 | 01 | custom_cnn | 42 | `custom_cnn_full_seed42_<ts>/` |
| C02 | 01 | custom_cnn | 123 | `custom_cnn_full_seed123_<ts>/` |
| C03 | 01 | custom_cnn | 2026 | `custom_cnn_full_seed2026_<ts>/` |
| M01 | 02 | mobilenetv2 | 42 | `mobilenetv2_full_seed42_<ts>/` |
| M02 | 02 | mobilenetv2 | 123 | … |
| M03 | 02 | mobilenetv2 | 2026 | … |
| E01 | 03 | efficientnetb0 | 42 | `efficientnetb0_full_seed42_<ts>/` |
| E02 | 03 | efficientnetb0 | 123 | … |
| E03 | 03 | efficientnetb0 | 2026 | … |

**Seed control:** Edit `SEEDS = [<one seed>]` in Cell 1 per session (no `SEEDS_TO_RUN` in code).

---

## 18. Resource and Storage Assessment

| Metric | Value |
|--------|-------|
| Relative runtime | Custom CNN < MobileNetV2 < EfficientNetB0 |
| Exact hours | **UNKNOWN_UNTIL_FULL_RUN** |
| Smoke bundle size | ~161 MB (9 smoke runs) |
| Recommended Drive free | ≥ 2 GB for 9 full runs |
| GPU | T4+; EfficientNet highest OOM risk |

---

## 19. Failure and Retry Policy

Documented in `COLAB_FULL_EXPERIMENT_EXECUTION_PLAN_CV2.md` and `OFFICIAL_RUN_VALIDATION_GATE_CV2.md`. Failed runs not registered. No selection among duplicates by test F1.

---

## 20. Official Run Validation Workflow

`00_governance/OFFICIAL_RUN_VALIDATION_GATE_CV2.md` — 30-item checklist → `VALID_OFFICIAL_RUN`.

---

## 21. Result Registration Workflow

Training → export → checksum → validation gate → `RESULT_REGISTRY.md` row. **No rows added in CV-2.**

---

## 22. Comparison Readiness

Notebook 04 not built. Input contract defined. Aggregation deferred to Phase CV-8 after valid full artifacts exist.

---

## 23. Presentation Result Injection Readiness

`RESULT_INJECTION_CONTRACT.md` defines slide mapping. Deck currently has no fabricated metrics — correct.

---

## 24. Blockers

| ID | Severity | Issue | Resolution |
|----|----------|-------|------------|
| B1 | P1 | EfficientNet preprocessing ambiguity on Colab TF | Pre-flight diagnostic cell before E01 |
| B2 | P2 | No `SEEDS_TO_RUN`; 3-seed loop risks timeout | Edit `SEEDS` to 1 element per session |
| B3 | P3 | Stale markdown headers in 02/03 Cell 0 | Update or link reconciliation doc |
| B4 | P3 | `RUN_MODE="smoke"` saved in notebooks | Operator sets `"full"` |
| B5 | P3 | TensorFlow unpinned (`>=2.12`) | Pin after first successful full run |

**No P0 scientific blockers identified.**

---

## 25. Readiness Decision

### **CONDITIONAL_GO**

**Conditions before launch:**

1. Set `RUN_MODE = "full"` on each notebook.
2. Run EfficientNet normalization pre-flight on Colab.
3. Execute **one seed per session** (edit `SEEDS` list).
4. Sync `src/` to Drive before each run.
5. Apply `OFFICIAL_RUN_VALIDATION_GATE_CV2.md` after each run before registry.

---

## 26. Exact Next Action

**CV-3:** Execute **C01** — `01_custom_cnn_v1_3.ipynb`, `RUN_MODE="full"`, `SEEDS=[42]`, GPU Colab, validate gate, do not register until `VALID_OFFICIAL_RUN`.

Do **not** start CV-3 automatically from this audit.

---

## Stop-condition scan (§22 prompt)

| # | Condition | Found? |
|---|-----------|--------|
| 1 | Different manifests across 01–03 | ❌ No |
| 2 | V2 manifests | ❌ No |
| 3 | Test in training/checkpoint | ❌ No |
| 4 | Augment on val/test | ❌ No |
| 5 | Seed state leak | ❌ No |
| 6 | MobileNet preprocess mismatch | ❌ No (smoke validated) |
| 7 | EfficientNet double scaling | ⚠️ Unverified on Colab — **pre-flight required** |
| 8 | Fine-tune semantics wrong | ❌ No (matches reconciliation) |
| 9 | Smoke caps in full | ❌ No |
| 10 | Seed directory overwrite | ❌ No (timestamped dirs) |
| 11 | Eval without best checkpoint reload | ❌ No |
| 12 | Smoke consumed as official | ❌ No comparison notebook yet |

---

## Execution safety search summary

| Pattern searched | Result |
|------------------|--------|
| `colab_artifacts/manifests/` (V2) | Not in v1_3 notebooks |
| `tomato_eda_artifacts.zip` (legacy) | Not in training notebooks |
| `test` in `model.fit` | Not found |
| `train_test_split` | Not in 01–03 |
| Smoke limits when `RUN_MODE=full` | Gated correctly in `build_training_config` |
