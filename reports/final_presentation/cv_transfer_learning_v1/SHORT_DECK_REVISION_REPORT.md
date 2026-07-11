# SHORT_DECK_REVISION_REPORT.md

**Phase:** CV-SLIDE-R2 — Final Presentation Compression & Restructuring  
**Date:** 2026-07-11  
**Deck:** `reports/final_presentation/cv_transfer_learning_v1/`

---

## Summary

Compressed main deck from **19 → 14 slides** following the 6-section narrative. All detailed technical content preserved in appendix (19 frames). Scientific integrity maintained: no fabricated metrics, no smoke results, no winner claims.

---

## Slide merge map

| Old slides | New slide | Action |
|------------|-----------|--------|
| 6 + 7 | 6 — Tiền xử lý & chia dữ liệu | Merged leakage + canonical counts + preprocessing + split chart |
| 8 + 9 + 10 | 7 — Tổng quan giải pháp | New TikZ: Custom CNN vs TL paths |
| 8 + 11 | 8 — Ba mô hình nghiên cứu | 3-column table, no winner |
| 13 + 14 | 10 — Thiết kế huấn luyện & đánh giá | Training protocol + Macro F1 policy |
| 13 (partial) | 11 — Thiết kế thực nghiệm | New 9-run matrix (design only) |
| 15 + 16 | 12 — Kết quả & so sánh | Progress + analysis framework (INJECTION TARGET) |
| 17 + 19 | 14 — Hướng phát triển & Q&A | Future work + closing |
| 18 | 13 — Kết luận & hạn chế | Added explicit limitations |

---

## Slides moved to appendix

- Custom CNN baseline architecture (old #9)
- Transfer Learning two-stage diagram (old #10)
- MobileNetV2 vs EfficientNetB0 detailed rationale (old #11)
- Chỉ số đánh giá & chọn mô hình (old #14)
- Khung phân tích kết quả (old #16)
- Bước thực thi tiếp theo (old #17)
- Toàn vẹn dữ liệu chi tiết (expanded from old #6)

---

## Figures reused / modified

| Figure | Path | Usage |
|--------|------|-------|
| Problem statement | `images/problem_statement_pipeline.png` | Slide 4 (reused) |
| Split class distribution | `images/eda/split_class_distribution.png` | Slide 6 (reused, smaller) |
| EDA class distribution | `images/eda/dataset_class_distribution.png` | Appendix (reused) |
| Sample images 1/2 | `images/eda/sample_images_part*.png` | Appendix (reused) |
| Custom CNN vs TL diagram | TikZ (new) | Slide 7 (created) |
| Pipeline end-to-end | TikZ (existing) | Slide 9 (reused) |

No result charts injected (no full-mode artifacts).

---

## Speaker notes

- Rewritten for 14 slides in `speaker_notes.md`
- Timing table: 12–15 min total (~45–65 s/slide)
- Transition sentences per slide included

---

## Build commands executed

```bash
cd reports/final_presentation/cv_transfer_learning_v1
latexmk -g -xelatex -bibtex -interaction=nonstopmode main.tex
pdftoppm -png -r 150 build/main.pdf build/slides_png/slide
pdftotext build/main.pdf build/verification/main.txt
# Contact sheet: Python PIL montage of slides 1–14
```

**Build status:** PASS (xelatex + bibtex, 33 pages)

---

## Files created

- `SHORT_DECK_RESTRUCTURE_AUDIT.md`
- `SHORT_DECK_REVISION_REPORT.md`
- `build/verification/contact_sheet.png` (regenerated)
- `build/slides_png/slide-*.png` (33 files, regenerated)

## Files modified

- `slides/01-intro.tex`
- `slides/02-dataset.tex`
- `slides/03-method.tex`
- `slides/04-experiment.tex`
- `slides/05-results.tex`
- `slides/06-conclusion.tex`
- `slides/99-backup.tex`
- `speaker_notes.md`
- `build/main.pdf` (recompiled)

## Files NOT modified (per scope)

- `notebooks/01–03`, `src/`, manifests, governance protocols, C01 execution package

---

## Remaining work before final defense

1. Run full-mode 9 training runs on Colab (`RUN_MODE="full"`)
2. Register artifacts in `RESULT_REGISTRY.md`
3. Inject results into slide 12 per `RESULT_INJECTION_CONTRACT.md`
4. Update conclusions (slide 13) only after valid official runs
5. Optional: remove unused `\pending` macros from `main.tex`; fix minor overfull boxes

---

## Decision

**SHORT_DECK_READY_WITH_MINOR_ISSUES**
