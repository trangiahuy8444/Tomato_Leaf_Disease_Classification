# Kaggle Preflight and C01 Operator Runbook

> **Phase:** CV-3C  
> **Audience:** Human operator (not autonomous agent)  
> **Status:** Preflight package ready — **do not start C01 until preflight reviewed**

---

## 1. What to upload to Kaggle

Upload the **minimal training package** (see `MINIMAL_REMOTE_TRAINING_PACKAGE.md`):

- `notebooks/00_kaggle_preflight_cv3c.ipynb` (**PREFLIGHT_REQUIRED**)
- `notebooks/01_custom_cnn_v1_3.ipynb` (for C01 later — not required for K0–K4)
- `src/` including:
  - `platform_config.py`
  - `preflight_diagnostics.py`
  - all seven existing training modules
- Canonical manifests under `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/`

You do **not** need the full repository.

---

## 2. What to attach as Kaggle dataset

Attach the **image tree** so manifest `relative_path` resolves:

```
/kaggle/input/<your-dataset-slug>/train/<class>/*.jpg
/kaggle/input/<your-dataset-slug>/val/<class>/*.jpg
```

Manifests stay in the code upload (not rewritten). Set `KAGGLE_DATASET_SLUG` in the preflight config cell to match your attachment slug.

---

## 3. How to open the preflight notebook

1. Create a new Kaggle Notebook.
2. Upload or clone the minimal package into `/kaggle/working/Tomato_Leaf_Disease_Classification` (or set `CODE_ROOT` explicitly).
3. Open `notebooks/00_kaggle_preflight_cv3c.ipynb`.
4. Add the image dataset as an **Input** to the notebook.

---

## 4. How to enable GPU

1. Notebook settings → **Accelerator → GPU** (T4 or better).
2. Re-run from the top after enabling GPU so K0 captures GPU visibility.

---

## 5. How to configure paths

In the first code cell, set (example):

```python
KAGGLE_DATASET_SLUG = "tomatoleaf"  # your actual slug
# DATASET_ROOT = Path("/kaggle/input/tomatoleaf")  # optional explicit override
# CODE_ROOT = Path("/kaggle/working/Tomato_Leaf_Disease_Classification")
```

`platform_config.configure_paths()` derives:

- `CODE_ROOT` — project code root
- `DATASET_ROOT` — image tree (`/kaggle/input/<slug>/`)
- `MANIFEST_DIR` — canonical manifests under `CODE_ROOT`
- `MODEL_OUTPUT_BASE` — writable output under `CODE_ROOT/colab_artifacts/preflight_cv3c`

---

## 6. How to run K0–K4

Run all cells **in order** through the final report cell:

| Gate | What it checks |
|------|----------------|
| K0 | Python, TensorFlow, GPU, module import paths |
| K1 | Manifest row counts (7596/1628/1629) + sample path resolution |
| K2 | `verify_manifest_sha256()` for run `v3_1_1_20260626T064606Z` |
| K3 | Preprocessing diagnostics for Custom CNN, MobileNetV2, EfficientNetB0 |
| K4 | Writable output probe under `MODEL_OUTPUT_BASE` |

**Do not run K5** during standard preflight.

---

## 7. How to interpret K3

| Verdict | Meaning |
|---------|---------|
| `PASS` | Tensor ranges and code path consistent with expected semantics |
| `CONDITIONAL_PASS` | Review required — e.g. EfficientNet Rescaling + `preprocess_input` overlap |
| `FAIL` | Do not proceed to E01; report back for scientific review |

**EfficientNet:** If K3 shows `CONDITIONAL_PASS` or `FAIL` for double-normalization risk, **do not patch preprocessing yourself**. Return the report for Cursor review.

---

## 8. What PASS means

- K0–K4 all `PASS` → overall status `READY_FOR_OPERATOR_REVIEW`
- Environment, data paths, manifest integrity, preprocessing diagnostics, and output writability are **technically** compatible with Kaggle
- This does **not** authorize official full-mode training automatically

---

## 9. What FAIL means

- Stop. Do not start C01 or any full run.
- Save `kaggle_preflight_report.json` and console log.
- Return artifacts to local repo for review.

---

## 10. What to send back to Cursor/local repo

1. `kaggle_preflight_report.json` (from `MODEL_OUTPUT_BASE`)
2. Full notebook output / console log (screenshot or `.log`)
3. Your `KAGGLE_DATASET_SLUG` and path configuration used
4. K3 verdicts for all three models (especially EfficientNet)

---

## 11. How C01 will be launched later (after review)

1. Confirm preflight reviewed and approved.
2. Open `notebooks/01_custom_cnn_v1_3.ipynb` on Kaggle (or Colab).
3. Set:
   - `RUN_MODE = "full"`
   - `SEEDS_TO_RUN = [42]`
   - `KAGGLE_DATASET_SLUG` (if Kaggle)
4. Enable GPU; run all cells.
5. Post-run: `verify_run_artifacts` per `C01_POST_RUN_VALIDATION_PROCEDURE.md`.

**Do not start C01 during CV-3C preflight.**

---

## 12. How to persist C01 artifacts after completion

Follow `KAGGLE_ARTIFACT_PERSISTENCE_RUNBOOK.md`:

- Download run directory from `MODEL_OUTPUT_BASE/<run_id>/`
- Verify checksums locally
- Register only after `VALID_OFFICIAL_RUN` gate

---

## 13. What to do if the session disconnects

- Kaggle: reattach dataset + code; **full restart** required for training (see `INTERRUPTION_RECOVERY_AUDIT.md`)
- Do not assume mid-epoch resume unless future resume patch is approved
- Preflight (K0–K4) can be re-run safely — it does not train models

---

## End state

# PREFLIGHT COMPLETE — RETURN REPORT FOR REVIEW

Do not start C01 until the preflight report has been reviewed locally.
