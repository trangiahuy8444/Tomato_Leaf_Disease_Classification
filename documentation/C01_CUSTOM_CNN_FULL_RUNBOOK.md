# C01 — Custom CNN Full Runbook (seed 42)

> **Run ID:** C01  
> **Notebook:** `notebooks/01_custom_cnn_v1_3.ipynb`  
> **Model:** Custom CNN | **Seed:** 42 | **Mode:** full  
> **Phase:** CV-3A — operator execution on Google Colab

---

## 1. Purpose

Execute the **first official full-mode** Custom CNN experiment (C01) on canonical frozen manifests. Output is eligible for `RESULT_REGISTRY.md` only after `C01_POST_RUN_VALIDATION_PROCEDURE.md` passes.

---

## 2. Prerequisites

- Google account with Colab GPU access (T4 or better)
- Project synced to Drive: `Tomato_Leaf_Disease_Classification/`
- Canonical EDA artifacts: `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/`
- Raw images: `raw_dataset/tomato/` (train/val/test class folders)
- Latest `src/` synced from git (post CV-3A patch)
- **≥ 500 MB** free Drive space (recommend ≥ 1 GB)

---

## 3. Expected project structure

```text
/content/drive/MyDrive/Tomato_Leaf_Disease_Classification/
├── notebooks/01_custom_cnn_v1_3.ipynb
├── src/{data_pipeline,model_builders,training_utils,evaluation_utils,artifact_utils,reproducibility}.py
├── raw_dataset/tomato/train|val|test/Tomato___<class>/*.jpg
└── colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/
    ├── train_manifest.csv
    ├── val_manifest.csv
    ├── test_manifest.csv
    └── class_mapping.json
```

---

## 4. Colab runtime selection

1. Open `01_custom_cnn_v1_3.ipynb` in Colab from Drive.
2. **Runtime → Change runtime type → GPU** (T4/A100).
3. Do **not** use CPU-only for full mode.

---

## 5. Drive mount verification

Run mount cell. **Pass if:**

```python
from pathlib import Path
PROJECT_ROOT = Path("/content/drive/MyDrive/Tomato_Leaf_Disease_Classification")
assert PROJECT_ROOT.exists(), f"Missing: {PROJECT_ROOT}"
```

**Fail:** Stop. Fix Drive path or upload project.

---

## 6. Project root verification

Cell 5 must print:

```text
PROJECT_ROOT: ... exists: True
MANIFEST_DIR exists: True
DATASET_ROOT exists: True
```

**Fail:** Stop. Sync missing folders.

---

## 7. Dataset root verification

`DATASET_ROOT = PROJECT_ROOT / "raw_dataset" / "tomato"`

Spot-check one manifest path resolves:

```python
import pandas as pd
train = pd.read_csv(MANIFEST_DIR / "train_manifest.csv")
sample = train.iloc[0]["relative_path"]
assert (DATASET_ROOT / sample).exists()
```

**Fail:** Stop. Re-download Kaggle dataset to correct layout.

---

## 8. Canonical manifest verification

Cell 7 must print SHA256 verification **PASS** and counts:

| Split | Expected rows |
|-------|---------------|
| train | **7596** |
| val | **1628** |
| test | **1629** |

Canonical run ID: `v3_1_1_20260626T064606Z`

**Fail:** Stop. Do not train on wrong manifests.

---

## 9. Notebook configuration verification

Cell 1 must show:

```text
MODEL: custom_cnn | RUN_MODE: full
SEEDS (official campaign): [42, 123, 2026]
SEEDS_TO_RUN (this session): [42]
early_stopping_patience=10 (registered protocol)
FULL MODE: official experiment — ...
```

**Fail if:** `RUN_MODE != full`, `42 not in SEEDS_TO_RUN`, or subset validation raises.

---

## 10. GPU verification

After TensorFlow import (Cell 2+):

```python
import tensorflow as tf
gpus = tf.config.list_physical_devices('GPU')
assert len(gpus) > 0, "No GPU visible — switch runtime to GPU"
print(gpus)
```

**Fail:** Stop. Change runtime.

---

## 11. Preflight checks (20-item)

| # | Check | Pass criterion |
|---|-------|----------------|
| 1 | Drive mounted | `PROJECT_ROOT.exists()` |
| 2 | PROJECT_ROOT | Path resolves |
| 3 | src/ | `src/visualization_utils.py` or `src/data_pipeline.py` importable |
| 4 | Manifests | Three CSV + class_mapping exist |
| 5 | class_mapping | 10 classes |
| 6 | DATASET_ROOT | Directory exists |
| 7 | SHA256 | `verify_manifest_sha256()` PASS |
| 8 | Image paths | Sample `relative_path` opens |
| 9 | Train count | 7596 |
| 10 | Val count | 1628 |
| 11 | Test count | 1629 |
| 12 | Classes | 10 unique in manifest |
| 13 | source_group_id | Column present |
| 14 | No SG crossing | Already guaranteed by canonical EDA PASS |
| 15 | Output writable | `MODEL_OUTPUT_BASE.mkdir` succeeds |
| 16 | Drive space | Operator confirms ≥ 500 MB free |
| 17 | GPU | `list_physical_devices('GPU')` non-empty |
| 18 | TF accelerator | GPU listed |
| 19 | Environment capture | Succeeds at end of run (not preflight) |
| 20 | C01 seed | `SEEDS_TO_RUN == [42]` |

**Any critical failure (1–11, 20): DO NOT TRAIN.**

---

## 12. Start C01

1. **Run All** from Cell 1 (or sequential through training cell).
2. Confirm Cell 9 prints: `Split sizes — train=7596, val=1628, test=1629`
3. Training may take **UNKNOWN_UNTIL_FULL_RUN** (early stopping may finish earlier).

---

## 13. What to monitor during training

- `val_loss` decreasing in logs
- Early stopping not firing in first epoch (unless already converged)
- No OOM errors
- Drive sync indicators (if Colab shows disconnect warning — note timestamp)

---

## 14. Expected output directory pattern

```text
colab_artifacts/custom_cnn/custom_cnn_full_seed42_<UTC_TIMESTAMP>/
```

Example: `custom_cnn_full_seed42_20260710T161500Z/`

Timestamp prevents overwrite of prior runs.

---

## 15. Completion checks

Cell 9 end must show:

```text
[artifact_utils] Run verification PASSED: .../custom_cnn_full_seed42_...
```

`run_log.txt` last line: `STATUS=COMPLETED`

---

## 16. Artifact synchronization checks

1. Confirm run directory exists on **Drive** (not only `/content/`).
2. Download or verify `run_metadata.json`: `"run_mode": "full"`, `"seed": 42`, `"not_for_reporting": false`
3. Note full `RUN_ID` path for validation.

---

## 17. Official validation gate procedure

Apply `00_governance/C01_POST_RUN_VALIDATION_PROCEDURE.md` locally or in Colab.

Only if status = `VALID_OFFICIAL_RUN` → fill registry template in that document.

**Do not** register if `not_for_reporting: true` or smoke mode.

---

## 18. Failure recovery

| Case | Action |
|------|--------|
| Training fails before checkpoint | Preserve `run_log.txt`; do not register; rerun with same config (new timestamp dir) |
| Fails after checkpoint, before test | Re-run evaluation from checkpoint if notebook supports — **not implemented**; safer to full re-run |
| Export fails after test | Re-export from checkpoint if possible; do not retrain without documenting |
| Drive disconnect | Compare Drive vs local; do not merge dirs |
| Duplicate C01 dirs | Never pick by test F1; use validation procedure provenance rules |

---

## 19. What NOT to do

- Do **not** run C02/C03 in same session (change `SEEDS_TO_RUN` only after C01 validated)
- Do **not** start MobileNetV2 or EfficientNetB0 notebooks
- Do **not** report metrics before validation gate
- Do **not** use smoke artifacts or V2 manifests
- Do **not** modify hyperparameters based on C01 test results for later runs

---

## 20. Exact next action after C01 completion

1. Run `C01_POST_RUN_VALIDATION_PROCEDURE.md` on artifact directory.
2. If `VALID_OFFICIAL_RUN` → register in `RESULT_REGISTRY.md` (manual row).
3. Prepare C02: set `SEEDS_TO_RUN = [123]` in Cell 1, new Colab session.
4. Do **not** start C02 until C01 validation passes.
