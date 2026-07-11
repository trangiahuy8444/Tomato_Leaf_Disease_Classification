# CROSS_NOTEBOOK_CONSISTENCY_AUDIT_CV2.md

> **Phase:** CV-2  
> **Date:** 2026-07-10  
> **Notebooks:** `01_custom_cnn_v1_3.ipynb`, `02_mobilenetv2_v1_3.ipynb`, `03_efficientnetb0_v1_3.ipynb`

---

## Consistency matrix

| Row | Custom CNN | MobileNetV2 | EfficientNetB0 | Classification |
|-----|------------|-------------|----------------|----------------|
| Canonical manifest path | `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/` | Same | Same | ✅ Consistent |
| `verify_manifest_sha256()` at startup | Yes (Cell 7) | Yes | Yes | ✅ Consistent |
| Image root | `PROJECT_ROOT/raw_dataset/tomato` | Same | Same | ✅ Consistent |
| `relative_path` join | `DATASET_ROOT / relative_path` via `data_pipeline` | Same | Same | ✅ Consistent |
| Input resolution | 224×224 (default in `build_tf_dataset`) | Same | Same | ✅ Consistent |
| Batch size | 32 | 32 | 32 | ✅ Consistent |
| Seed list | `[42, 123, 2026]` | Same | Same | ✅ Consistent |
| Seed loop | `for seed in SEEDS` — all 3 per session | Same | Same | ✅ Consistent |
| Augmentation policy | `build_augmentation_layer()` train only | Same | Same | ✅ Consistent |
| Val/test augmentation | `None` | Same | Same | ✅ Consistent |
| Preprocessing | `preprocess_fn=None`; Rescaling in model | `mobilenet_v2.preprocess_input` | `efficientnet.preprocess_input` | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Optimizer stage 1 | Adam @ 1e-3 | Adam @ 1e-3 | Adam @ 1e-3 | ✅ Consistent |
| LR finetune | N/A | 1e-5 | 1e-5 | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Epochs stage 1 (full) | 80 | 30 | 30 | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Epochs finetune (full) | N/A | 30 | 30 | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Early stopping monitor | `val_loss` | Same | Same | ✅ Consistent |
| Patience | 10 (+ runtime guard) | Same | Same | ✅ Consistent |
| Checkpoint policy | `StageCheckpointManager`, `two_stage=False` | `two_stage=True` | `two_stage=True` | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Global checkpoint | stage1 only | min(stage1, finetune) val_loss | Same | **EXPECTED_MODEL_SPECIFIC_DIFFERENCE** |
| Test evaluation | After `load_best_checkpoint` | Same | Same | ✅ Consistent |
| Image-level metrics | `compute_image_level_metrics` | Same | Same | ✅ Consistent |
| Source-group metrics | `aggregate_source_group_predictions` | Same | Same | ✅ Consistent |
| Output pattern | `{model}_{mode}_seed{N}_{UTC}/` | Same | Same | ✅ Consistent |
| `not_for_reporting` | `run_mode=="smoke"` | Same | Same | ✅ Consistent |
| Artifact verification | `verify_run_artifacts` end of loop | Same | Same | ✅ Consistent |
| Class weighting | `"none"` in config | Same | Same | ✅ Consistent |
| `RUN_MODE` default (saved) | `"smoke"` | Same | Same | ⚠️ Operator must set `"full"` |

---

## UNINTENDED_EXPERIMENTAL_DRIFT findings

| ID | Finding | Severity | Action |
|----|---------|----------|--------|
| D1 | Notebook Cell 0 markdown in 02/03 cites stale hyperparams (30 layers, 1e-4, 20 epochs) | P3 | Update markdown or link to reconciliation doc before Colab |
| D2 | `IMAGE_SIZE` in Cell 1 not passed to `build_tf_dataset` (implicit 224 default) | P3 | Optional pass-through for maintainability |
| D3 | No `SEEDS_TO_RUN` filter — only full `SEEDS` loop | P2 | Document 1-seed/session operator practice; optional future `EXECUTION_CONTROL_ONLY` override |

No drift in manifest paths, split logic, seed list, augmentation, or test isolation.

---

## EXPECTED_MODEL_SPECIFIC_DIFFERENCE (documented)

1. **Preprocessing:** Custom CNN rescales inside model; TL uses Keras `preprocess_input` in pipeline (`TRAINING_PROTOCOL_v1.md` §12).
2. **Training stages:** CNN single stage; TL two stages with fine-tune.
3. **Fine-tune scope:** MobileNet last 50 layers; EfficientNet all backbone layers (BN frozen).
4. **Epoch budget:** CNN 80; TL 30+30.

These are preregistered in `TRAINING_PROTOCOL_v1.md` and `PROTOCOL_IMPLEMENTATION_RECONCILIATION_CV1.md`.
