# RESULT_INJECTION_CONTRACT.md

> **Phase:** CV-2  
> **Deck:** `reports/final_presentation/cv_transfer_learning_v1/`  
> **Rule:** No manual metric entry; no smoke data; no fabrication

---

## 1. Source of truth

| Artifact | Path (after CV-8) |
|----------|-------------------|
| Per-seed results | `colab_artifacts/comparison/seed_results.csv` |
| Model aggregates | `colab_artifacts/comparison/summary_results.json` |
| Comparison table | `colab_artifacts/comparison/comparison_table.csv` |
| Official runs | `00_governance/RESULT_REGISTRY.md` |

Only rows with `VALID_OFFICIAL_RUN` status.

---

## 2. Slide mapping

| Slide (current) | Update trigger | Data source |
|-----------------|----------------|-------------|
| **Tiến độ hiện tại** | Each model completes 3 seeds | Registry count: N/9 valid |
| **Khung phân tích kết quả** | After first valid run | Replace framework text with **one** aggregate table (mean ± std) — not 4 PENDING slides |
| **New: Kết quả tổng hợp** (optional) | All 9 valid | `comparison_table.csv` → Macro F1 bar chart |
| **Confusion matrix** (appendix or main) | Per reporting rule below | `confusion_matrix_image_level.png` from selected run |
| **Phân tích lỗi** | After predictions available | `test_predictions_image_level.csv` misclassification samples |
| **Trade-off hiệu năng–phức tạp** | When params/size/timing in artifacts | `summary_results.json` + `performance_complexity_tradeoff.png` |
| **Kết luận** | After Notebook 04 + policy | Winner statement **only** if 3 seeds/model complete |

---

## 3. Confusion matrix reporting rule (pre-registered)

**Option (recommended):** Fixed seed **42** per model for illustrative CM in slides; aggregate comparison uses mean Macro F1 across all seeds.

**Prohibited:** Cherry-pick seed with best test F1 for display.

Document chosen rule in slide footnote when injecting.

---

## 4. Automation preference

Prefer regenerating figures via `presentation_figures.ipynb` or a dedicated `inject_results.py` reading JSON/CSV — not hand-typed LaTeX tables.

---

## 5. Until full results exist

Keep current progress deck unchanged except **Tiến độ** checkboxes (completed vs pending counts).

Do not add numeric result cells.
