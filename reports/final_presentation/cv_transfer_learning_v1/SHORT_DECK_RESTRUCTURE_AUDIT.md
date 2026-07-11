# SHORT_DECK_RESTRUCTURE_AUDIT.md

**Phase:** CV-SLIDE-R2  
**Deck:** `reports/final_presentation/cv_transfer_learning_v1/`  
**Audit date:** 2026-07-11  
**Authoritative sources:** `00_governance/CANONICAL_EDA_RUN.md`, `RESULT_INJECTION_CONTRACT.md`, `RESULT_REGISTRY.md`

---

## A. Inventory — 19 main slides (before)

| # | Source file | Frame title | Classification |
|---|-------------|-------------|----------------|
| 1 | `main.tex` | (Title) | **KEEP** → #1 |
| 2 | `main.tex` | Mục lục | **KEEP** → #2 |
| 3 | `01-intro.tex` | Bối cảnh và động lực | **KEEP** (retitle) → #3 |
| 4 | `01-intro.tex` | Phát biểu bài toán & câu hỏi trung tâm | **KEEP** (retitle) → #4 |
| 5 | `02-dataset.tex` | Tổng quan dataset | **KEEP** → #5 |
| 6 | `02-dataset.tex` | Toàn vẹn dữ liệu: duplicate & leakage | **MERGE** → #6 |
| 7 | `02-dataset.tex` | Tập canonical & phân bố lớp | **MERGE** → #6 |
| 8 | `03-method.tex` | Khung so sánh ba mô hình | **MERGE** → #7, #8 |
| 9 | `03-method.tex` | Custom CNN baseline (from scratch) | **MOVE_TO_APPENDIX** |
| 10 | `03-method.tex` | Transfer Learning — hai giai đoạn | **MOVE_TO_APPENDIX** |
| 11 | `03-method.tex` | MobileNetV2 vs EfficientNetB0 | **MERGE** → #8; detail → appendix |
| 12 | `04-experiment.tex` | Pipeline thực nghiệm end-to-end | **KEEP** (retitle) → #9 |
| 13 | `04-experiment.tex` | Thiết kế thực nghiệm & kiểm soát công bằng | **MERGE** → #10, #11 |
| 14 | `05-results.tex` | Chỉ số đánh giá & chính sách chọn mô hình | **MERGE** → #10 |
| 15 | `05-results.tex` | Tiến độ hiện tại: hoàn thành vs chờ chạy | **MERGE** → #12 |
| 16 | `05-results.tex` | Khung phân tích kết quả sau full-mode | **MERGE** → #12 |
| 17 | `06-conclusion.tex` | Bước thực thi tiếp theo | **MOVE_TO_APPENDIX** |
| 18 | `06-conclusion.tex` | Kết luận & nhận định hiện tại | **KEEP** (expand hạn chế) → #13 |
| 19 | `06-conclusion.tex` | Cảm ơn & Q&A | **MERGE** → #14 |

---

## B. Target 14-slide structure (after)

| # | Title | Section | Source action |
|---|-------|---------|---------------|
| 1 | TITLE | — | `main.tex` |
| 2 | OUTLINE (6 sections) | — | `main.tex` |
| 3 | Bối cảnh | 01 | `01-intro.tex` |
| 4 | Bài toán & mục tiêu | 01 | `01-intro.tex` |
| 5 | Tổng quan dataset | 02 | `02-dataset.tex` |
| 6 | Tiền xử lý & chia dữ liệu | 02 | `02-dataset.tex` (merged 6+7) |
| 7 | Tổng quan giải pháp đề xuất | 03 | `03-method.tex` (new TikZ diagram) |
| 8 | Ba mô hình nghiên cứu | 03 | `03-method.tex` (merged 8+11) |
| 9 | Pipeline thực thi end-to-end | 04 | `04-experiment.tex` |
| 10 | Thiết kế huấn luyện & đánh giá | 04 | `04-experiment.tex` + `05-results` metrics |
| 11 | Thiết kế thực nghiệm | 05 | `05-results.tex` (new 9-run matrix) |
| 12 | Kết quả & so sánh mô hình | 05 | `05-results.tex` (RESULT INJECTION TARGET) |
| 13 | Kết luận & hạn chế | 06 | `06-conclusion.tex` |
| 14 | Hướng phát triển & Q&A | 06 | `06-conclusion.tex` |

**Verified:** `build/main.nav` → `\insertmainframenumber {14}`

---

## C. Appendix inventory (after)

19 appendix frames (pages 15–33): EDA flow, inventory, lineage, class distribution, preprocessing, sample images, data integrity detail, TL two-stage, MobileNet/EfficientNet rationale, metrics policy, analysis framework, next steps, Custom CNN / TL configs, hyperparameter table, future work, references.

---

## D. Canonical data verification

| Field | Deck value | CANONICAL_EDA_RUN | Status |
|-------|------------|-------------------|--------|
| Total images | 10,853 | 10,853 | ✓ |
| Train | 7,596 | 7,596 | ✓ |
| Val | 1,628 | 1,628 | ✓ |
| Test | 1,629 | 1,629 | ✓ |
| Classes | 10 | 10 | ✓ |
| Source groups | 9,822 | 9,822 | ✓ |
| Excluded duplicates | 147 | 147 | ✓ |
| Leakage crossings | 0, PASS | PASS | ✓ |

---

## E. Scientific integrity audit

| Check | Status |
|-------|--------|
| No fabricated metrics | **PASS** |
| No smoke metrics as results | **PASS** |
| No winner claims | **PASS** |
| No PENDING grid in main deck | **PASS** |
| Slide 12 modularity (`INJECT` comment) | **PASS** |
| `\pending` macro unused in main frames | **PASS** (defined in `main.tex` only) |

---

## F. Build & visual QA

| Artifact | Status |
|----------|--------|
| `build/main.pdf` | **PASS** (33 pages: 14 main + 19 appendix) |
| `build/slides_png/` | **PASS** (33 PNGs @ 150 DPI) |
| `build/verification/contact_sheet.png` | **PASS** (14 main slides, 2×7 grid) |
| `build/verification/main.txt` | **PASS** |
| Overfull boxes | **WARN** (5 minor in log) |

---

## G. Decision

**SHORT_DECK_READY_WITH_MINOR_ISSUES**

Minor issues: (1) unused `\pending` macros remain in `main.tex`; (2) minor overfull boxes on slides 4, 6, 7; (3) no official full-mode results to inject into slide 12.
