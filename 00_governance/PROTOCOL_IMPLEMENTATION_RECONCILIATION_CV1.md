# PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md

> **Phase:** CV-1  
> **Date:** 2026-07-10  
> **Investigator:** Cursor (evidence-based audit)  
> **Conclusion:** `DOCUMENTATION_DRIFT — NOT A SCIENTIFIC BLOCKER`  
> **Action taken:** Amendment record (this file). Protocol v1 **not modified**.

---

## 1. Investigation scope

Reconcile `00_governance/TRAINING_PROTOCOL_v1.md` descriptions with
`src/model_builders.py` implementation, per audit finding on Transfer Learning
classifier heads.

---

## 2. Evidence collected

### 2.1 Git history

| File | First commit | Date |
|---|---|---|
| `src/model_builders.py` | `46fef31` | 2026-06-28 14:46 +0700 |
| `00_governance/TRAINING_PROTOCOL_v1.md` | `46fef31` (same commit) | 2026-06-28 14:46 +0700 |

Single initial commit contains both files. No prior git history for either.
Development occurred 2026-06-26 per `CHANGELOG.md`; git commit is 2026-06-28.

### 2.2 CHANGELOG

`CHANGELOG.md` (2026-06-26, Phase 3B.0):

* `TRAINING_PROTOCOL_v1.md` created as preregistered protocol.
* `src/model_builders.py` created same phase.
* No entry documenting an explicit decision to use a simplified TL head.

### 2.3 DECISION_LOG

No entry explicitly choosing `GAP → Dropout → Dense` over
`GAP → Dense(256) → Dropout → Dense` for transfer models.

Phase 3B.3 (2026-06-26) updated `model_builders.py` for parameter accounting
and checkpoint policy only — **not** classifier head architecture.

### 2.4 Timestamp / creation order (inferred)

Both protocol and implementation were authored in the same Phase 3B.0 session
(2026-06-26). The protocol §11 text likely reflects the **proposed solution
report** design (Dense intermediate layer), while `model_builders.py` was
implemented with a **simplified head** from the first training code version.
Neither was changed after smoke v1.3 runs.

### 2.5 Smoke v1.3 architecture evidence

Run: `mobilenetv2_smoke_seed2026_20260627T013440Z`

From `model_summary_stage1.txt` (actual trained model):

```text
mobilenetv2_1.00_224 (frozen)
→ global_avg_pool
→ classifier_dropout
→ predictions (Dense, 10 classes)
Trainable params: 12,810
```

This matches `build_mobilenetv2_feature_extraction()` in `model_builders.py`.
It does **not** match `TRAINING_PROTOCOL_v1.md` §11
(`Dense(256, relu) → Dropout(0.3)`).

Custom CNN smoke run `custom_cnn_smoke_seed2026_20260627T012711Z`:
`parameter_count.json` reports `total_params: 459722` — consistent with
4 Conv blocks + `Dense(256)` head per protocol §9 and `build_custom_cnn()`.

---

## 3. Discrepancy table

| Model | TRAINING_PROTOCOL_v1.md | model_builders.py (canonical code) | Smoke v1.3 evidence |
|---|---|---|---|
| **Custom CNN** | §9: 4 Conv blocks + GAP + Dense(256) + Dropout + Softmax | Matches | ✅ 459,722 params |
| **MobileNetV2 head** | §11: GAP → Dense(256) → Dropout(0.3) → Dense(10) | GAP → Dropout(0.4) → Dense(10) | ✅ summary confirms |
| **EfficientNetB0 head** | §11: GAP → BN → Dense(256) → Dropout(0.4) → Dense(10) | GAP → Dropout(0.4) → Dense(10) | ✅ same pattern |

---

## 4. Decision: Option A (amendment, not blocker)

**Classification:** `DOCUMENTATION_DRIFT`

**Rationale:**

1. **Custom CNN (midterm scope)** — protocol and implementation **match**.
   No drift affects Phase CV-2 / CV-3.
2. **Transfer Learning (final scope)** — implementation predates any full-mode
   scientific results. Smoke v1.3 already exercised the implemented
   architecture. Changing code now to match stale protocol text would
   invalidate smoke evidence without scientific benefit.
3. No `DECISION_LOG` entry explicitly mandated Dense(256) for TL at
   implementation time — the drift appears to be **protocol text not updated**
   when simplified heads were coded.
4. Preregistered protocol v1 remains **frozen** as historical preregistration.
   This amendment documents the **effective architecture for official CV
   experiments** without retroactively editing §11.

**This is NOT classified as a scientific blocker** because:

* Midterm experiments use Custom CNN only (no drift).
* Full TL experiments have not started; amendment is registered **before**
  any full-mode TL results.
* Changing implementation post-smoke would cause more traceability harm than
  documenting the drift.

---

## 5. Effective architecture for official CV experiments

### Custom CNN (midterm + final baseline)

Per `TRAINING_PROTOCOL_v1.md` §9 and `build_custom_cnn()` — **no amendment
needed**.

### MobileNetV2 (final only)

**Effective head (canonical):**

```text
MobileNetV2 backbone (ImageNet, frozen in stage 1)
→ GlobalAveragePooling2D
→ Dropout(0.4)
→ Dense(10, softmax)
```

Fine-tune: unfreeze top 50 backbone layers; LR=1e-5; global checkpoint selection.

### EfficientNetB0 (final only)

**Effective head (canonical):**

```text
EfficientNetB0 backbone (ImageNet, frozen in stage 1)
→ GlobalAveragePooling2D
→ Dropout(0.4)
→ Dense(10, softmax)
```

Fine-tune: unfreeze all backbone layers (BN frozen); LR=1e-5; global checkpoint.

---

## 6. Required actions (completed in CV-1)

| Action | Status |
|---|---|
| Keep `TRAINING_PROTOCOL_v1.md` unchanged (historical preregistration) | ✅ |
| Create this amendment record | ✅ |
| Reference effective architecture in `CV_PROJECT_SCOPE.md` | ✅ |
| Do NOT silently edit protocol §11 | ✅ |
| Do NOT change `model_builders.py` in CV-1 | ✅ |

### Optional future action (not CV-1)

If user requires strict protocol-text alignment: create `TRAINING_PROTOCOL_v1_AMENDMENT.md`
formally superseding §11 for TL heads only, after user review. Not required
for CV-2 gate.

---

## 7. Blocker status

```text
SCIENTIFIC BLOCKER: NONE
CV-2 GATE: CLEAR (for Custom CNN pre-full readiness)
```

Transfer Learning full runs should reference **this amendment** in methodology
sections rather than `TRAINING_PROTOCOL_v1.md` §11 verbatim.
