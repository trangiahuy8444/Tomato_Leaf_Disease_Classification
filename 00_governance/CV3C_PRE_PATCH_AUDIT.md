# CV-3C Pre-Patch Audit

> **Phase:** CV-3C  
> **Date:** 2026-07-11  
> **Purpose:** Document notebook state **before** CV-3C patches (from repository inspection + CV-3B audit).

---

## 1. Summary table (pre-patch)

| Check | NB01 | NB02 | NB03 |
|---|---|---|---|
| `RUN_MODE` current value | `full` | `smoke` | `smoke` |
| `SEEDS` | `[42, 123, 2026]` | `[42, 123, 2026]` | `[42, 123, 2026]` |
| `SEEDS_TO_RUN` exists | Yes (`[42]`) | **No** | **No** |
| Training loop iterable | `SEEDS_TO_RUN` | `SEEDS` (all 3) | `SEEDS` (all 3) |
| `PROJECT_ROOT` assumption | Hardcoded Colab Drive | Hardcoded Colab Drive | Hardcoded Colab Drive |
| `DATASET_ROOT` derivation | `PROJECT_ROOT / raw_dataset/tomato` | same | same |
| `MANIFEST_DIR` derivation | `PROJECT_ROOT / colab_artifacts/eda_runs/v3_1_1_.../manifests` | same | same |
| `MODEL_OUTPUT_BASE` derivation | `PROJECT_ROOT / colab_artifacts/custom_cnn` | `.../mobilenetv2` | `.../efficientnetb0` |
| Drive-specific import exists | Unconditional `drive.mount` in Cell 4 | same | same |
| Kaggle-compatible today | **No** (unconditional Colab mount) | **No** | **No** |

---

## 2. Affected cells (pre-patch)

| Notebook | Cell | Role |
|----------|------|------|
| NB01 | 1 | Config (`SEEDS_TO_RUN` present since CV-3A) |
| NB01 | 4 | Unconditional Colab Drive mount |
| NB01 | 5 | Hardcoded `/content/drive/MyDrive/Tomato_Leaf_Disease_Classification` |
| NB01 | 9 | `for seed in SEEDS_TO_RUN` |
| NB02 | 1 | Config — no `SEEDS_TO_RUN` |
| NB02 | 4–5 | Colab-only paths |
| NB02 | 9 | `for seed in SEEDS` |
| NB03 | 1 | Config — no `SEEDS_TO_RUN` |
| NB03 | 4–5 | Colab-only paths |
| NB03 | 9 | `for seed in SEEDS` |

All three notebooks: **12 cells** (indices 0–11).

---

## 3. Exact path logic (pre-patch)

```python
PROJECT_ROOT = Path("/content/drive/MyDrive/Tomato_Leaf_Disease_Classification")
MANIFEST_DIR = PROJECT_ROOT / "colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests"
DATASET_ROOT = PROJECT_ROOT / "raw_dataset/tomato"
MODEL_OUTPUT_BASE = PROJECT_ROOT / "colab_artifacts/<model_subdir>"
```

Cell 4 (all notebooks):

```python
from google.colab import drive
drive.mount("/content/drive")
```

---

## 4. Exact seed loop logic (pre-patch)

**NB01 (CV-3A):**

```python
SEEDS = [42, 123, 2026]
SEEDS_TO_RUN = [42]
# validation: subset + non-empty
for seed in SEEDS_TO_RUN:
    ...
```

**NB02 / NB03:**

```python
SEEDS = [42, 123, 2026]
for seed in SEEDS:
    ...
```

No duplicate-seed rejection on NB02/03. No session seed selector.

---

## 5. Stale Markdown (pre-patch)

- NB02/03 markdown headers still described multi-seed smoke runs without `SEEDS_TO_RUN` session policy.
- `KAGGLE_9_RUN_CAMPAIGN_PLAN.md` (CV-3B) noted NB02/03 missing `SEEDS_TO_RUN`.
- `MINIMAL_REMOTE_TRAINING_PACKAGE.md` referenced operator path overrides but notebooks did not implement platform layer.

---

## 6. Implementation decision (CV-3C)

**Option B selected:** shared `src/platform_config.py` — reduces duplication across three training notebooks and preflight notebook without hiding scientific parameters.

---

*Audit completed before CV-3C modifications. Post-patch state: `EXECUTION_CONTROL_UNIFICATION_CV3C.md`, `CV3C_NOTEBOOK_VALIDATION_REPORT.md`.*
