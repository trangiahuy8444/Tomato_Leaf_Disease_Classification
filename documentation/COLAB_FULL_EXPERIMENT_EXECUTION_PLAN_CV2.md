# COLAB_FULL_EXPERIMENT_EXECUTION_PLAN_CV2.md

> **Phase:** CV-2  
> **Date:** 2026-07-10  
> **Scope:** 9 official full-mode runs on Google Colab

---

## 1. Required Drive layout

```text
/content/drive/MyDrive/Tomato_Leaf_Disease_Classification/
├── notebooks/
│   ├── 01_custom_cnn_v1_3.ipynb
│   ├── 02_mobilenetv2_v1_3.ipynb
│   └── 03_efficientnetb0_v1_3.ipynb
├── src/
│   ├── data_pipeline.py
│   ├── model_builders.py
│   ├── training_utils.py
│   ├── evaluation_utils.py
│   ├── artifact_utils.py
│   └── reproducibility.py
├── raw_dataset/
│   └── tomato/
│       ├── train/Tomato___<class>/*.jpg
│       ├── val/...
│       └── test/...
├── colab_artifacts/
│   └── eda_runs/
│       └── v3_1_1_20260626T064606Z/
│           └── manifests/
│               ├── train_manifest.csv
│               ├── val_manifest.csv
│               ├── test_manifest.csv
│               └── class_mapping.json
└── documentation/
    └── COLAB_TRAINING_GUIDE_v1_3.md
```

**Path variables in notebooks:**

| Variable | Value |
|----------|-------|
| `PROJECT_ROOT` | `/content/drive/MyDrive/Tomato_Leaf_Disease_Classification` |
| `DATASET_ROOT` | `PROJECT_ROOT / "raw_dataset" / "tomato"` |
| `MANIFEST_DIR` | `PROJECT_ROOT / "colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests"` |
| `MODEL_OUTPUT_BASE` | `PROJECT_ROOT / "colab_artifacts/<model_name>"` |

---

## 2. Pre-flight (every session)

1. Mount Drive; confirm `PROJECT_ROOT` exists.
2. Runtime: **GPU** (T4 or better).
3. Sync latest `src/` from git to Drive.
4. Cell 1: `RUN_MODE = "full"`.
5. Cell 7: `verify_manifest_sha256()` → PASS (7596 / 1628 / 1629).
6. Confirm `DATASET_ROOT` exists.
7. For EfficientNet: run normalization pre-flight (see §5).

---

## 3. Seed execution model

**Current implementation:** Each notebook loops `for seed in SEEDS` where `SEEDS = [42, 123, 2026]` in **one** Colab session.

**There is no `SEEDS_TO_RUN` override** in v1_3 notebooks.

| Option | Description | Recommendation |
|--------|-------------|----------------|
| A | Run all 3 seeds in one session | ⚠️ Timeout risk for TL full mode |
| B | Add `SEEDS_TO_RUN` filter | `EXECUTION_CONTROL_ONLY` — not implemented; propose for CV-2.1 if needed |
| C | Manual edit `SEEDS = [42]` per session | ✅ **Recommended now** — edit Cell 1 before each run |

**Retry policy:** Re-run failed seed with same config; new timestamp → new directory (no overwrite).

---

## 4. Execution order (scientific + operational)

| Step | Action | Prerequisite |
|------|--------|--------------|
| 1 | Custom CNN full — seed 42 | Pre-flight |
| 2 | Custom CNN full — seed 123 | Step 1 validated or independent |
| 3 | Custom CNN full — seed 2026 | Same |
| 4 | **Gate:** 3× `VALID_OFFICIAL_RUN` for Custom CNN | `OFFICIAL_RUN_VALIDATION_GATE_CV2.md` |
| 5 | MobileNetV2 full — 3 seeds (1/session recommended) | Steps 1–4 |
| 6 | **Gate:** 3× MobileNetV2 validated | |
| 7 | EfficientNetB0 full — 3 seeds (1/session **required**) | Steps 5–6 |
| 8 | **Gate:** 3× EfficientNetB0 validated | |
| 9 | Phase CV-8: aggregation / Notebook 04 | All 9 valid |

**Scientific constraint:** Do not change TL hyperparameters based on Custom CNN or MobileNet **test** results. Configs are frozen in `build_training_config`.

---

## 5. EfficientNet pre-flight (mandatory)

Before first EfficientNet full run, add diagnostic cell:

```python
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB0
base = EfficientNetB0(input_shape=(224,224,3), include_top=False, weights=None)
print([l.name for l in base.layers[:5]])
```

If internal `Rescaling` exists **and** pipeline uses `efficientnet.preprocess_input`, document single normalization path or apply fix before full run.

---

## 6. Post-run per seed

1. Confirm `run_log.txt` → `STATUS=COMPLETED`.
2. Run validation gate checklist.
3. Download or verify artifacts on Drive.
4. Do **not** register in `RESULT_REGISTRY` until `VALID_OFFICIAL_RUN`.

---

## 7. Storage estimate

| Source | Estimate |
|--------|----------|
| Smoke v1.3 bundle (9 runs, 2 epochs) | ~161 MB ZIP |
| Full-mode per run (heuristic) | ~50–150 MB (checkpoints + logs) |
| 9 full runs total | **≥ 1–2 GB** recommended free on Drive |

Exact runtime: **UNKNOWN_UNTIL_FULL_RUN**. Relative order: Custom CNN < MobileNetV2 < EfficientNetB0 (full backbone fine-tune).

---

## 8. Interruption recovery

| Failure point | Action |
|---------------|--------|
| Before test eval | Re-run same seed (new dir) |
| After checkpoint, before export | Re-evaluate from `best_checkpoint` if notebook supports partial resume — **not implemented**; full re-run safer |
| Drive disconnect | Verify which files reached Drive; do not merge partial dirs |

See `00_governance/OFFICIAL_RUN_VALIDATION_GATE_CV2.md` for duplicate handling.
