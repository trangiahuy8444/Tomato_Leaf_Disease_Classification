# Kaggle Dataset Compatibility Audit

> **Phase:** CV-3B  
> **Date:** 2026-07-11  
> **Canonical EDA run:** `v3_1_1_20260626T064606Z`

---

## 1. Verdict

| Question | Answer |
|----------|--------|
| Direct Kaggle attach compatible? | **YES, with path mapping** |
| Mapping required? | **YES** — operator must set `DATASET_ROOT` to the package root that matches manifest `relative_path` |
| Manifest changes required? | **NO** |

---

## 2. Manifest `relative_path` contract

Sample from `train_manifest.csv` (verified in repo):

```text
train/Tomato___Bacterial_spot/01375198-62af-4c40-bddf-f3c11107200b___GCREC_Bact.Sp 5914.JPG
```

Resolution rule (code): `full_path = DATASET_ROOT / relative_path`  
(`src/data_pipeline.py`, `_make_decode_fn`)

---

## 3. Canonical dataset layout (EDA evidence)

From `dataset_tree_summary.json` (real Colab run):

| Property | Value |
|----------|-------|
| `package_root` | `.../raw_dataset/tomato` |
| `layout_type` | `presplit` |
| Partitions | `train/`, `val/` (10 classes each) |
| Class folder pattern | `Tomato___<ClassName>/` |

Test images in canonical manifests use paths under `test/` (from EDA split); they are **not** the Kaggle presplit val folder — they come from the canonical group-aware split.

---

## 4. Kaggle dataset `kaustubhb999/tomatoleaf` layout

Typical Kaggle unzip:

```text
/kaggle/input/tomatoleaf/
├── train/<class>/*.jpg
└── val/<class>/*.jpg
```

This matches manifest prefix `train/...` and `val/...` **if**:

```python
DATASET_ROOT = Path("/kaggle/input/tomatoleaf")
```

**Not compatible without adjustment:**

```python
DATASET_ROOT = Path("/kaggle/input/tomatoleaf/tomato")  # WRONG if no extra tomato/ level
DATASET_ROOT = PROJECT_ROOT / "raw_dataset" / "tomato"  # WRONG on Kaggle unless copied there
```

---

## 5. Path model: CODE / DATA / MANIFEST / OUTPUT

| Symbol | Colab (current Cell 5) | Kaggle (recommended) |
|--------|------------------------|----------------------|
| `CODE_ROOT` | `/content/drive/MyDrive/Tomato_Leaf_Disease_Classification` | `/kaggle/working/Tomato_Leaf_Disease_Classification` (copy from input dataset) |
| `MANIFEST_ROOT` | `CODE_ROOT/colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests` | Same relative path under `CODE_ROOT`, or read-only attach |
| `DATASET_ROOT` | `CODE_ROOT/raw_dataset/tomato` | `/kaggle/input/tomatoleaf` (if structure matches) |
| `OUTPUT_ROOT` | `CODE_ROOT/colab_artifacts/<model>/` | `/kaggle/working/colab_artifacts/<model>/` |

Kaggle `/kaggle/input/` is read-only. Manifests may be read from input; **run outputs must write under `/kaggle/working/`**.

---

## 6. Compatibility matrix

| Scenario | Compatible | Action |
|----------|:----------:|--------|
| Attach Kaggle tomatoleaf + manifests in code bundle | ✓ | Set `DATASET_ROOT=/kaggle/input/tomatoleaf` |
| Copy repo `raw_dataset/tomato/` to Kaggle working | ✓ | Set `DATASET_ROOT=/kaggle/working/.../raw_dataset/tomato` |
| Use Kaggle train/val folders as split labels | ✗ | **PROHIBITED** — violates canonical manifest policy |
| Point `MANIFEST_DIR` at legacy `colab_artifacts/manifests/` | ✗ | Wrong SHA256 registry path |

---

## 7. Preflight path test (K1)

```python
from pathlib import Path
from src.data_pipeline import load_manifest

MANIFEST_DIR = Path("<MANIFEST_ROOT>")
DATASET_ROOT = Path("<DATASET_ROOT>")

for split in ("train", "val", "test"):
    rows = load_manifest(MANIFEST_DIR, split)
    missing = [r["relative_path"] for r in rows[:50]
               if not (DATASET_ROOT / r["relative_path"]).exists()]
    if missing:
        raise RuntimeError(f"{split}: first missing = {missing[0]}")
print("K1 PASS: 50-sample path probe OK per split")
```

Full run should extend probe to 100% or rely on TF decode errors during smoke.

---

## 8. Conflicts: documentation vs code

| Source | Says | Code says | Resolution |
|--------|------|-----------|------------|
| `colab_artifacts/README.md` | Flat `colab_artifacts/manifests/` | v1_3 uses `eda_runs/v3_1_1_.../manifests/` | **Trust code** (notebooks Cell 5) |
| `src/config.py` `MANIFEST_DIRNAME` | `colab_artifacts/manifests` | Training notebooks hardcode EDA run path | **Trust notebooks** for 01–03 |

---

## 9. Decision

**Direct attach compatible** with operator path mapping. No manifest regeneration. No dataset relabeling.
