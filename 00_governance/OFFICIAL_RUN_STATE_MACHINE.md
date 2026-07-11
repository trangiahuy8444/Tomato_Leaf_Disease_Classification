# Official Run State Machine

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Purpose:** Prevent duplicate official runs, partial registration, and checkpoint/run confusion

---

## 1. States

```text
NOT_STARTED
    ↓ (K0–K5 preflight)
PREFLIGHT_PASS
    ↓ (model.fit begins)
TRAINING
    ↓ (best checkpoint saved)
CHECKPOINT_AVAILABLE
    ↓ (fit ends all stages)
TRAINING_COMPLETE
    ↓ (test predict + metrics)
EVALUATION_COMPLETE
    ↓ (verify_run_artifacts)
ARTIFACT_VERIFIED
    ↓ (Output dataset / Drive sync)
PERSISTED
    ↓ (C01 validation procedure)
VALID_OFFICIAL_RUN
    ↓ (RESULT_REGISTRY entry)
REGISTERED
```

Failure/back edges:

- Any state → **FAILED** (unrecoverable error; preserve dir)
- `TRAINING` interrupt with checkpoint → `CHECKPOINT_AVAILABLE` (not COMPLETE)
- `CHECKPOINT_AVAILABLE` without evaluation → **not** `VALID_OFFICIAL_RUN`

---

## 2. State definitions

| State | Entry criteria | Scientific eligibility |
|-------|----------------|:----------------------:|
| `NOT_STARTED` | No RUN_DIR or empty | No |
| `PREFLIGHT_PASS` | K0–K2 pass; K3 for EfficientNet | No |
| `TRAINING` | `run_metadata.status=running`, fit active | No |
| `CHECKPOINT_AVAILABLE` | `best_model.keras` exists loadable | No |
| `TRAINING_COMPLETE` | All stages finished, global checkpoint finalized | No |
| `EVALUATION_COMPLETE` | Test CSVs + metrics JSON written | No |
| `ARTIFACT_VERIFIED` | `verify_run_artifacts()` pass | No |
| `PERSISTED` | Artifacts on durable storage | No |
| `VALID_OFFICIAL_RUN` | Full validation gate (C01 procedure) | **Candidate** |
| `REGISTERED` | Entry in `RESULT_REGISTRY.md` | **Yes** |

---

## 3. Transition table

| From | To | Trigger | Auto? |
|------|-----|---------|:-----:|
| NOT_STARTED | PREFLIGHT_PASS | Preflight cells pass | ✓ |
| PREFLIGHT_PASS | TRAINING | Cell 9 starts seed loop | ✓ |
| TRAINING | CHECKPOINT_AVAILABLE | ModelCheckpoint saves | ✓ |
| TRAINING | TRAINING_COMPLETE | All stages + finalize_global_checkpoint | ✓ |
| TRAINING | FAILED | Exception / unrecoverable interrupt | ✓ |
| CHECKPOINT_AVAILABLE | TRAINING | Same session continues | ✓ |
| CHECKPOINT_AVAILABLE | FAILED | Kernel died; incomplete | Operator |
| TRAINING_COMPLETE | EVALUATION_COMPLETE | predict + export metrics | ✓ |
| EVALUATION_COMPLETE | ARTIFACT_VERIFIED | verify_run_artifacts | ✓ |
| ARTIFACT_VERIFIED | PERSISTED | Output save confirmed | **Operator** |
| PERSISTED | VALID_OFFICIAL_RUN | Validation sections A–G | **Operator** |
| VALID_OFFICIAL_RUN | REGISTERED | Registry write | **Operator** |

**Operator confirmation required:** PERSISTED, VALID_OFFICIAL_RUN, REGISTERED.

---

## 4. Anti-patterns prevented

| Anti-pattern | Prevention |
|--------------|------------|
| Register partial run | Require ARTIFACT_VERIFIED + validation gate |
| Treat checkpoint as finished experiment | CHECKPOINT_AVAILABLE ≠ VALID_OFFICIAL_RUN |
| Duplicate official seed | Check REGISTERED before PREFLIGHT_PASS |
| Lose artifacts | PERSISTED required before closing session |
| Smoke → report | `not_for_reporting` blocks REGISTERED |

---

## 5. Mapping to v1_3 artifacts

| State | Primary evidence file |
|-------|----------------------|
| TRAINING | `run_metadata.status=running` |
| CHECKPOINT_AVAILABLE | `checkpoints/*/best_model.keras` or `best_checkpoint/` |
| TRAINING_COMPLETE | `checkpoint_selection.json` + both histories (TL) |
| EVALUATION_COMPLETE | `test_predictions_*.csv`, `*_metrics.json` |
| ARTIFACT_VERIFIED | `verify_run_artifacts` stdout + `artifact_checksums.json` |
| PERSISTED | External Output dataset / Drive path recorded |
| VALID_OFFICIAL_RUN | Checklist in `C01_POST_RUN_VALIDATION_PROCEDURE.md` |
| REGISTERED | `RESULT_REGISTRY.md` row |

---

## 6. Mermaid diagram

```mermaid
stateDiagram-v2
    [*] --> NOT_STARTED
    NOT_STARTED --> PREFLIGHT_PASS : K0-K5 pass
    PREFLIGHT_PASS --> TRAINING : fit starts
    TRAINING --> CHECKPOINT_AVAILABLE : checkpoint saved
    TRAINING --> TRAINING_COMPLETE : stages done
    TRAINING --> FAILED : error
    CHECKPOINT_AVAILABLE --> TRAINING : same session
    CHECKPOINT_AVAILABLE --> FAILED : disconnect
    TRAINING_COMPLETE --> EVALUATION_COMPLETE : test export
    EVALUATION_COMPLETE --> ARTIFACT_VERIFIED : verify_run_artifacts
    ARTIFACT_VERIFIED --> PERSISTED : operator save
    PERSISTED --> VALID_OFFICIAL_RUN : validation gate
    VALID_OFFICIAL_RUN --> REGISTERED : registry
    FAILED --> [*]
    REGISTERED --> [*]
```

---

## 7. Campaign tracker fields (recommended)

| Field | Example |
|-------|---------|
| run_id | `custom_cnn_full_seed42_20260711T120000Z` |
| model | custom_cnn |
| seed | 42 |
| platform | kaggle / colab |
| state | PERSISTED |
| output_slug | `tomato-runs-c01-20260711` |
| validation_status | VALID_OFFICIAL_RUN / pending |
