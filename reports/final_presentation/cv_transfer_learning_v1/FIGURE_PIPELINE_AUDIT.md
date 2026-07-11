# FIGURE_PIPELINE_AUDIT.md

**Audit date:** 2026-07-10  
**Scope:** `notebooks/presentation_figures.ipynb`, `notebooks/presentation_problem_statement_figure.ipynb`, `src/visualization_utils.py`

---

## 1. Duplicate responsibilities found

| Capability | `presentation_figures.ipynb` | `presentation_problem_statement_figure.ipynb` | `visualization_utils.py` |
|------------|------------------------------|-----------------------------------------------|--------------------------|
| Path configuration | ✓ Full (all outputs) | ✓ Partial (pipeline only) | — |
| Class distribution plots | ✓ manifest + canonical copy fallback | ✗ | `plot_class_distribution`, `plot_split_class_distribution` |
| Sample images part1/2 | ✓ manifest + contact-sheet fallback | ✓ partial (generation cell added) | `plot_sample_images_horizontal_parts`, `split_sample_images_contact_sheet` |
| Problem statement pipeline | ✓ fallback + manifest | ✓ duplicate sections | `plot_problem_statement_pipeline`, `plot_problem_statement_from_contact_sheet`, `_render_problem_statement_figure` |
| Preview / display | ✓ | ✓ | — |

**Overlap severity:** HIGH — two notebooks orchestrate the same problem-statement and sample-image outputs with duplicated path cells and divergent section structure.

**Plotting logic duplication:** LOW — implementations live in `visualization_utils.py`; notebooks mostly call shared functions. No inline matplotlib duplication in notebooks.

---

## 2. Canonical notebook decision

**Chosen canonical:** `notebooks/presentation_figures.ipynb`

**Rationale:**
- Documents all five presentation PNG outputs in one place.
- Includes manifest-based generation and canonical-artifact fallback paths.
- Vietnamese instructions aligned with slide paths in `slides/02-dataset.tex` and `slides/01-intro.tex`.

**`presentation_problem_statement_figure.ipynb`:** Mark **deprecated** — retain as thin wrapper pointing to canonical notebook (documented in notebook header + this file). Do not delete (provenance).

---

## 3. Functions reused (canonical mapping)

| Output path | Function | Primary input | Fallback |
|-------------|----------|---------------|----------|
| `images/eda/dataset_class_distribution.png` | `plot_class_distribution` | inventory or merged manifest | Copy from `colab_artifacts/.../eda_artifacts/` |
| `images/eda/split_class_distribution.png` | `plot_split_class_distribution` | train/val/test CSV | Copy canonical PNG |
| `images/eda/sample_images_part1.png` | `plot_sample_images_horizontal_parts` | `DATASET_ROOT` + train manifest | `split_sample_images_contact_sheet` from `sample_images.png` |
| `images/eda/sample_images_part2.png` | (same) | (same) | (same) |
| `images/problem_statement_pipeline.png` | `plot_problem_statement_pipeline` | `DATASET_ROOT` + train manifest | `plot_problem_statement_from_contact_sheet` |

**Seed policy:** `SEED = 42` in notebook; functions accept `seed` parameter for reproducible sampling.

---

## 4. Required figure-quality fixes (post-audit)

| Issue | Fix |
|-------|-----|
| Diagonal unreadable class labels | Add `_short_class_display_name()` + horizontal bar charts in `plot_class_distribution` / `plot_split_class_distribution` with `presentation_mode=True` |
| Problem figure red circle | Remove circle + “vùng đốm” from `_render_problem_statement_figure` |
| Figure dimensions | Use `figsize=(14, 5.5)` for distribution plots when `presentation_mode=True` |
| DPI | 150 for EDA charts; 180 for problem statement (unchanged) |

---

## 5. Unresolved dependencies

| Dependency | Required for | Local repo status |
|------------|--------------|-------------------|
| `raw_dataset/tomato/` | Real-image sample panels & problem statement | **Not present** — fallback used |
| `colab_artifacts/eda_runs/v3_1_1_20260626T064606Z/manifests/*.csv` | Manifest-based plots | **Present** |
| `colab_artifacts/.../eda_artifacts/sample_images.png` | Contact-sheet fallback | **Present** (in ZIP extract) |
| `colab_artifacts/.../eda_artifacts/*.png` | Distribution copy fallback | **Present** |

---

## 6. Post-revision figure outputs (expected)

After regeneration (manifest-based where possible, fallback otherwise):

```
reports/final_presentation/cv_transfer_learning_v1/images/
├── problem_statement_pipeline.png      # revised: no localization annotation
└── eda/
    ├── dataset_class_distribution.png  # optional backup only after deck trim
    ├── split_class_distribution.png    # main deck slide 7
    ├── sample_images_part1.png         # backup only
    └── sample_images_part2.png         # backup only
```

---

*Figure pipeline audit complete.*
