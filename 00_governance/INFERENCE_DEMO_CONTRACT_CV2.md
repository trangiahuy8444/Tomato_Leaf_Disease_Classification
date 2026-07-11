# INFERENCE_DEMO_CONTRACT_CV2.md

> **Phase:** CV-2 (design contract)  
> **Date:** 2026-07-10  
> **Status:** `05_inference_demo.ipynb` — **PLANNED, NOT IMPLEMENTED**

---

## 1. Purpose

Demonstration-only notebook for single-image inference after official model selection. **Not** an evaluation protocol.

---

## 2. Model source (post-comparison only)

| Field | Rule |
|-------|------|
| Selection timing | Only after Notebook 04 + `MODEL_SELECTION_POLICY` applied |
| Checkpoint | `best_checkpoint/best_model.keras` from winning official run |
| Run directory | Exact path from `RESULT_REGISTRY.md` entry |
| Config | `config.json` from same run (preprocessing semantics) |

Must not use smoke checkpoints or interim full runs not registered as official.

---

## 3. Input contract

| Field | Rule |
|-------|------|
| Images | Single image or small batch (≤10) |
| Preprocessing | Match selected model (`preprocess_fn` or in-model rescaling) |
| Class mapping | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/class_mapping.json` |
| Resolution | 224×224 RGB |

---

## 4. Output contract

| Output | Description |
|--------|-------------|
| Predicted class name | From class_mapping |
| Confidence | Softmax probability of argmax |
| Top-k probabilities | Optional k=3 |
| Visualization | Optional image + label overlay (no lesion localization unless method supports it) |

---

## 5. Scientific separation

The inference demo **must not**:

- Influence model selection
- Alter test-set evaluation
- Introduce new metrics into `RESULT_REGISTRY`
- Replace Notebook 04 aggregation

Tag any demo output as `DEMONSTRATION_ONLY` / `NOT_FOR_REPORTING` unless explicitly part of a separate usability study (out of scope).

---

## 6. Implementation note

Notebook 05 **does not exist** (2026-07-10). Implement after Phase CV-8 comparison completes.
