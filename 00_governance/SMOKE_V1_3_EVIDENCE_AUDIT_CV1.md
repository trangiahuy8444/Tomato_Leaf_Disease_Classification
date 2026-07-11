# SMOKE_V1_3_EVIDENCE_AUDIT_CV1.md

> **Phase:** CV-1  
> **Audit date:** 2026-07-10  
> **Method:** Direct filesystem inspection + automated artifact verification script  
> **Does NOT use:** README prose, PROJECT_STATUS claims, or prior audit text alone.

---

## 1. Verdict

```text
SMOKE_V1_3_TECHNICAL_READINESS: PASS
READY_FOR_FULL_TRAINING: YES
SCIENTIFIC_RESULTS_AVAILABLE: NO
```

Smoke v1.3 confirms **pipeline technical readiness only**.
Smoke metrics remain `NOT_FOR_REPORTING` and must not enter midterm/final reports.

---

## 2. Audit bundle

| Field | Value |
|---|---|
| File | `colab_artifacts/phase3b_smoke_v1_3_artifacts_20260627T015322Z.zip` |
| Exists | ✅ Yes |
| Size | 169,038,482 bytes (~161 MB) |
| SHA256 (verified 2026-07-10) | `1166fe240042ca35e23142d91b2ea82aa35d42ef7f4ad08e299a91d9bcba754b` |
| Inventory | `colab_artifacts/phase3b_smoke_v1_3_inventory_20260627T015322Z.json` |
| Inventory `reporting_status` | `NOT_FOR_REPORTING` |
| Inventory `purpose` | `Independent Phase 3B v1.3 smoke audit` |
| Models in inventory | `custom_cnn`, `mobilenetv2`, `efficientnetb0` |

---

## 3. Per-model run audit (2026-06-27 runs)

All runs audited against `artifact_utils.REQUIRED_ARTIFACTS` plus transfer-model
extras (`model_summary_finetune.txt`, `training_history_finetune.csv`).

### 3.1 Custom CNN — 3/3 PASS

| Run directory | Seed | status | not_for_reporting | checkpoint stage |
|---|---|---|---|---|
| `custom_cnn_smoke_seed42_20260627T012437Z` | 42 | completed | true | stage1 |
| `custom_cnn_smoke_seed123_20260627T012603Z` | 123 | completed | true | stage1 |
| `custom_cnn_smoke_seed2026_20260627T012711Z` | 2026 | completed | true | stage1 |

Checks per run: all required artifacts present; `run_log.txt` ends
`STATUS=COMPLETED`; `config.json` → `early_stopping_patience=10`,
`stage1_epochs_max=2`; `image_level_metrics.json` → `not_for_reporting: true`.

### 3.2 MobileNetV2 — 3/3 PASS

| Run directory | Seed | status | not_for_reporting | checkpoint stage |
|---|---|---|---|---|
| `mobilenetv2_smoke_seed42_20260627T012934Z` | 42 | completed | true | finetune |
| `mobilenetv2_smoke_seed123_20260627T013223Z` | 123 | completed | true | finetune |
| `mobilenetv2_smoke_seed2026_20260627T013440Z` | 2026 | completed | true | finetune |

Transfer extras present. Global checkpoint selection exercised (finetune stage
selected — consistent with 2-epoch smoke budget).

### 3.3 EfficientNetB0 — 3/3 PASS

| Run directory | Seed | status | not_for_reporting | checkpoint stage |
|---|---|---|---|---|
| `efficientnetb0_smoke_seed42_20260627T014129Z` | 42 | completed | true | finetune |
| `efficientnetb0_smoke_seed123_20260627T014531Z` | 123 | completed | true | finetune |
| `efficientnetb0_smoke_seed2026_20260627T014850Z` | 2026 | completed | true | finetune |

---

## 4. Aggregate checks

| Check | Result |
|---|---|
| Bundle exists | ✅ |
| Inventory exists | ✅ |
| All 3 models represented | ✅ |
| All 3 seeds per model (2026-06-27) | ✅ `[42, 123, 2026]` each |
| `run_mode=smoke` in all configs | ✅ |
| `not_for_reporting=true` in all run_metadata | ✅ |
| `not_for_reporting=true` in all image_level_metrics | ✅ |
| Checkpoint selection JSON present | ✅ |
| Evaluation outputs (predictions, CM, metrics) | ✅ all runs |
| Failed runs in v1.3 set | ❌ None among 2026-06-27 runs |
| Full-mode runs | ❌ None (expected) |

---

## 5. Distinction: technical readiness vs scientific results

| Concept | Status |
|---|---|
| Pipeline can execute train → checkpoint → evaluate → export | ✅ Proven by smoke v1.3 |
| Smoke metrics usable in CV reports | ❌ **PROHIBITED** |
| Full-mode Custom CNN results | ❌ Not yet run |
| Full-mode TL results | ❌ Not yet run |

---

## 6. Governance registration

This audit supersedes `PROJECT_STATUS.md` entry
`READY_FOR SHORT TRANSFER SMOKE VERIFICATION` (2026-06-26).

**New status:** `READY_FOR_FULL_TRAINING` (technical gate only).

Registered in: `PROJECT_STATUS.md` § Computer Vision Track (2026-07-10).
