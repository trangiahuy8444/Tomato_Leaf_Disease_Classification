# CV-3C Notebook Validation Report

> **Date:** 2026-07-11  
> **Scope:** Notebooks 00 (preflight), 01, 02, 03 v1_3

---

## 1. JSON parse validation

| Notebook | JSON valid |
|----------|:----------:|
| `00_kaggle_preflight_cv3c.ipynb` | PASS |
| `01_custom_cnn_v1_3.ipynb` | PASS |
| `02_mobilenetv2_v1_3.ipynb` | PASS |
| `03_efficientnetb0_v1_3.ipynb` | PASS |

---

## 2. Code-cell syntax (`ast.parse`)

| Notebook | Code cells | Syntax |
|----------|:----------:|:------:|
| `00_kaggle_preflight_cv3c.ipynb` | 7 | PASS (all) |
| `01_custom_cnn_v1_3.ipynb` | 6 executable | PASS (cells 1,4,5,6,7,9) |
| `02_mobilenetv2_v1_3.ipynb` | 6 executable | PASS |
| `03_efficientnetb0_v1_3.ipynb` | 6 executable | PASS |

**Note:** Cell 2 in training notebooks is `!pip install` shell magic — excluded from `ast.parse` (expected).

---

## 3. Loop checks

| Notebook | `for seed in SEEDS:` | `for seed in SEEDS_TO_RUN:` |
|----------|:--------------------:|:---------------------------:|
| NB01 | Absent | Present (cell 9) |
| NB02 | Absent | Present (cell 9) |
| NB03 | Absent | Present (cell 9) |

---

## 4. Seed campaign invariance

| Notebook | `SEEDS` value |
|----------|---------------|
| NB01 | `[42, 123, 2026]` |
| NB02 | `[42, 123, 2026]` |
| NB03 | `[42, 123, 2026]` |

`SEEDS_TO_RUN` validation present in all three (subset, non-empty, no duplicates).

---

## 5. Platform portability checks

| Check | NB01 | NB02 | NB03 | Preflight |
|-------|:----:|:----:|:----:|:---------:|
| `EXECUTION_PLATFORM` detection | Yes (cell 4) | Yes | Yes | Yes |
| Conditional Colab `drive.mount` | Yes | Yes | Yes | Yes |
| `platform_config.configure_paths` | Yes (cell 5) | Yes | Yes | Yes |
| `validate_paths` | Yes | Yes | Yes | Yes |
| `spot_check_manifest_paths` | Yes | Yes | Yes | Yes |
| `test_output_writable` | Yes | Yes | Yes | Yes |
| `print_import_provenance` | Yes | Yes | Yes | Yes |
| Unconditional `from google.colab import drive` at module level | **No** | **No** | **No** | **No** |

---

## 6. `RUN_MODE` values

| Notebook | `RUN_MODE` |
|----------|------------|
| NB01 | `full` |
| NB02 | `smoke` |
| NB03 | `smoke` |

---

## 7. Stale platform assumptions

- No remaining `for seed in SEEDS` in training loops.
- No unconditional Colab Drive mount in cells 4–5.
- Markdown cells may still reference historical Colab-only wording; operational path logic is platform-aware.

---

## 8. Verdict

**NOTEBOOK_STATIC_VALIDATION: PASS**

*Runtime Kaggle execution not performed in CV-3C — preflight gates K0–K4 status pending operator run.*
