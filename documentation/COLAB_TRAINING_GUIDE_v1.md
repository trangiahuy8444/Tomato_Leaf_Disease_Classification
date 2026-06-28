# COLAB_TRAINING_GUIDE_v1.md — Training Execution Guide

> **Version:** v1  
> **Date:** 2026-06-26  
> **Applies to:** `01_custom_cnn.ipynb`, `02_mobilenetv2.ipynb`, `03_efficientnetb0.ipynb`

---

## Prerequisites

Before running any training notebook, you must have:

1. A completed and verified canonical EDA run with Run ID `v3_1_1_20260626T064606Z`.
2. The canonical manifests extracted at:
   ```
   Tomato_Leaf_Disease_Classification/colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/
   ```
3. The Kaggle dataset downloaded to:
   ```
   Tomato_Leaf_Disease_Classification/raw_dataset/tomato/
   ```
   (same location as used during EDA)
4. The full project folder (including `src/`) synced to Google Drive.

---

## 1. Google Colab Runtime Setup

**Use a GPU runtime for all training notebooks.**

1. Open a training notebook in Google Colab.
2. Navigate to **Runtime → Change runtime type**.
3. Select **Hardware accelerator: GPU** (recommended: T4 for initial runs).
4. Click **Save**.

Confirm GPU availability:
```python
import tensorflow as tf
print(tf.config.list_physical_devices('GPU'))
```
The output must show at least one GPU device.

---

## 2. Google Drive Mount

Each notebook mounts Google Drive automatically via:
```python
from google.colab import drive
drive.mount('/content/drive')
```

Your project folder must be at:
```
/content/drive/MyDrive/Tomato_Leaf_Disease_Classification/
```

If your Drive folder has a different path, update `PROJECT_ROOT` in the **Configuration cell** before running.

---

## 3. Configuration Cell

The **first code cell** in each notebook contains the configuration:

```python
MODEL_NAME  = "custom_cnn"   # Do not change — set by each notebook
RUN_MODE    = "smoke"        # Change to "full" for real training
SEEDS       = [42, 123, 2026]
BATCH_SIZE  = 32
EPOCHS_MAX  = 50
...
```

**Before running:**
- Set `RUN_MODE = "smoke"` for the first run (pipeline test).
- Set `RUN_MODE = "full"` only after smoke mode passes without errors.

---

## 4. Execution Order (Required)

Always run in this order:

```
Step 1: Smoke test  →  01_custom_cnn.ipynb      (RUN_MODE="smoke")
Step 2: Smoke test  →  02_mobilenetv2.ipynb     (RUN_MODE="smoke")
Step 3: Smoke test  →  03_efficientnetb0.ipynb  (RUN_MODE="smoke")
Step 4: Full train  →  01_custom_cnn.ipynb      (RUN_MODE="full")
Step 5: Full train  →  02_mobilenetv2.ipynb     (RUN_MODE="full")
Step 6: Full train  →  03_efficientnetb0.ipynb  (RUN_MODE="full")
```

Do not skip smoke mode. Smoke mode verifies manifest loading, dataset pipeline,
model construction, checkpointing, evaluation, and artifact export — end to end.

---

## 5. Smoke Mode

Smoke mode (`RUN_MODE = "smoke"`) is a **pipeline test only**:
- Uses a small stratified subset (~200 train, ~50 val, ~50 test images).
- Runs for 2 epochs only.
- Runs all 3 seeds (smoke runs are fast — < 5 minutes on T4).

**Smoke mode output files are labelled `NOT_FOR_REPORTING`.**
Do not cite smoke accuracy, F1, or confusion matrix in any results section.

A smoke run is considered **successful** when:
- All 3 seeds complete without error.
- `run_metadata.json` has `"status": "completed"` for each seed.
- All required artifact files exist in the output directory.
- The terminal prints `COMPLETED: <RUN_ID>` for each seed.

---

## 6. Full Mode

Full mode (`RUN_MODE = "full"`) runs real training:
- Uses all canonical train (7,596) and val (1,628) rows.
- Runs up to 50 epochs per seed with early stopping (patience=15).
- Evaluates on test set after each seed's best checkpoint is selected.
- Expected runtime: 30–90 minutes per notebook on T4 GPU (varies by architecture).

**Important:** Each model×seed combination creates its own timestamped output directory:
```
colab_artifacts/<model_name>/<model>_full_seed<S>_<TIMESTAMP>/
```

---

## 7. Saving Artifacts to Google Drive

All artifacts are written directly to Drive via `PROJECT_ROOT`. After each notebook:

1. Verify the output directory exists in Drive:
   ```
   MyDrive/Tomato_Leaf_Disease_Classification/colab_artifacts/<model_name>/
   ```
2. Check that `run_metadata.json` has `"status": "completed"`.
3. The artifact verification cell at the end of each notebook also confirms this.

For backup, download the full `colab_artifacts/<model_name>/` folder after each model completes.

---

## 8. Identifying a Completed Run

A run is complete when ALL of the following are true:

1. The final cell prints:
   ```
   COMPLETED: <RUN_ID>
   Image-level  accuracy: X.XXXX
   Source-group accuracy: X.XXXX
   Num test images: 1629 | Source groups: 1481
   ```
2. `<RUN_DIR>/run_metadata.json` contains `"status": "completed"`.
3. `<RUN_DIR>/run_log.txt` ends with `STATUS=COMPLETED`.
4. `<RUN_DIR>/artifact_checksums.json` lists all required artifacts.
5. Both confusion matrix PNGs exist (image-level and source-group-level).

---

## 9. Resuming After Runtime Disconnect

If the Colab runtime disconnects mid-training:

1. Check which seeds completed (look for their output directories).
2. Check `run_metadata.json` in each seed directory for `"status": "completed"` or `"failed"`.
3. If a seed failed partway, its directory will be incomplete. Do not attempt to merge partial artifacts.
4. Re-run the full notebook. Already-completed seeds will create new timestamped directories — this is safe.
5. Do not delete incomplete run directories; they serve as evidence of the failure.

---

## 10. Files to Download for Audit

After all full runs complete, download these files for each (model, seed):

```
run_metadata.json          — run status and config
image_level_metrics.json   — all image-level metrics
source_group_level_metrics.json  — all source-group metrics
classification_report_image_level.csv
classification_report_source_group_level.csv
confusion_matrix_image_level.png
confusion_matrix_source_group_level.png
training_curves.png
training_history.csv
environment.json
parameter_count.json
artifact_checksums.json
```

---

## 11. Test Leakage Prevention Checklist

Before starting full training on any model, confirm:

- [ ] Architecture is fixed (not tuned from test results).
- [ ] Augmentation policy is fixed (per TRAINING_PROTOCOL_v1.md §6).
- [ ] Learning rate schedule is fixed.
- [ ] Unfreezing depth (for MobileNetV2, EfficientNetB0) is fixed.
- [ ] Checkpoint selection rule is fixed (minimum val_loss).
- [ ] You have NOT looked at test set predictions from a previous partial run.

Test evaluation is a **one-time, final measurement** per model.

---

## 12. Reporting Requirements

When reporting results, always state:

```
Canonical EDA Run:  v3_1_1_20260626T064606Z
Num test images:    1,629
Num source groups:  1,481
Evaluation levels:  IMAGE-LEVEL + SOURCE-GROUP-LEVEL
Seeds:              [42, 123, 2026]
Class weighting:    NONE
```

Report both per-seed results and mean ± std across seeds.

Do not compare models using smoke results.

---

## 13. Common Issues

| Issue | Likely Cause | Fix |
|---|---|---|
| `RuntimeError: Canonical manifest verification FAILED` | Wrong manifest path or manifests modified | Check `MANIFEST_DIR` path; verify SHA256 matches `CANONICAL_EDA_RUN.md` |
| `FileNotFoundError: No such file or directory: .../train/...` | Dataset not downloaded to Drive | Run EDA notebook first to download dataset, or download manually |
| `ModuleNotFoundError: No module named 'src'` | `PROJECT_ROOT` not in `sys.path` | Check `PROJECT_ROOT` path in config cell |
| Slow training without GPU | GPU not enabled | Runtime → Change runtime type → GPU |
| `run_metadata.status == "failed"` | Exception during training | Check `run_log.txt` for `STATUS=FAILED:` message |
