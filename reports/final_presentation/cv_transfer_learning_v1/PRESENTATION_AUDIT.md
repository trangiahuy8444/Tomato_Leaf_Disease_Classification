# PRESENTATION_AUDIT.md

**Deck:** `reports/final_presentation/cv_transfer_learning_v1/`  
**Audit date:** 2026-07-10  
**Current PDF:** `build/main.pdf` — 43 pages (pre-revision)  
**Authoritative sources:** `00_governance/CANONICAL_EDA_RUN.md`, `RESULT_REGISTRY.md`, `TRAINING_PROTOCOL_v1.md`, `MODEL_SELECTION_POLICY.md`, `EVALUATION_PROTOCOL_v1.md`

---

## A. Slide inventory (43 pages, pre-revision)

| # | Title | Purpose | Action | Reason |
|---|-------|---------|--------|--------|
| 1 | (Title) | Cover | **KEEP** | Required opening |
| 2 | Mục lục | Roadmap | **KEEP** | Navigation for 6 sections |
| 3 | Bối cảnh và động lực | Motivation | **KEEP** | Answers “why important?” |
| 4 | Phát biểu bài toán | Visual problem statement | **KEEP** (revise figure) | Core task illustration; remove lesion-localization cue in figure |
| 5 | Đặc tả bài toán | I/O specification | **MERGE** → slide 4–5 combo | Overlaps with slide 4 caption; merge with central question |
| 6 | Thách thức: Custom CNN vs TL | Central RQ | **MERGE** → slide 5 | Alert block becomes central question on problem slide |
| 7 | Quy trình EDA — tổng quan | EDA flowchart | **MOVE TO BACKUP** | Too detailed for main deck; absorbed into compact integrity slide |
| 8 | Nguồn dữ liệu Kaggle | Dataset source | **MERGE** → new “Dataset overview” | Combine with key inventory facts |
| 9 | Kiểm kê & decode | Inventory detail | **MOVE TO BACKUP** | Implementation-level EDA |
| 10 | Exact duplicates | Duplicate audit | **MERGE** → “Data integrity” | Key number (147) only in main |
| 11 | Source-group lineage | Lineage detail | **MERGE** → “Data integrity” | Key number (9,822 groups) only in main |
| 12 | Kết quả sau EDA | Summary table | **MERGE** → “Canonical dataset” | Redundant with slides 13–17 |
| 13 | Phân bố lớp (toàn bộ) | Class distribution figure | **MERGE** → canonical slide | One distribution figure sufficient in main |
| 14 | Chia train/val/test | Split algorithm | **MOVE TO BACKUP** | Algorithm detail for appendix |
| 15 | Kiểm soát data leakage | Leakage validation | **MERGE** → “Data integrity” | PASS + 0 crossings is main message |
| 16 | Đóng băng manifest | Manifest freeze | **MERGE** → integrity or pipeline | One sentence in main; details in backup |
| 17 | Phân bố lớp theo split | Split distribution figure | **KEEP** (main) | Best single figure for canonical split |
| 18 | Tiền xử lý | Preprocessing | **MOVE TO BACKUP** | Protocol detail |
| 19 | Augmentation | Augmentation policy | **MOVE TO BACKUP** | Matches `TRAINING_PROTOCOL_v1.md` §6; not main-story |
| 20 | Ví dụ ảnh mẫu (1/2) | Sample images | **MOVE TO BACKUP** | Visual backup only |
| 21 | Ví dụ ảnh mẫu (2/2) | Sample images | **MOVE TO BACKUP** | Visual backup only |
| 22 | Tổng quan ba mô hình | Model comparison table | **KEEP** | Framework slide |
| 23 | Lý do chọn MobileNetV2 & EfficientNetB0 | TL rationale | **KEEP** (trim RQ3 ref) | Distinct presentation value |
| 24 | Custom CNN baseline | Architecture | **KEEP** (compact) | Baseline slide |
| 25 | TL — hai giai đoạn | TL strategy diagram | **MERGE** → one TL slide | Combine with slide 26 |
| 26 | TL — chi tiết | TL bullets | **MERGE** → slide 25 | Redundant split |
| 27 | MobileNetV2 | Model config table | **MOVE TO BACKUP** | Verbose; rationale on slide 23 |
| 28 | EfficientNetB0 | Model config table | **MOVE TO BACKUP** | Verbose; rationale on slide 23 |
| 29 | Tổng quan pipeline | End-to-end pipeline | **KEEP** (expand) | Single visual pipeline |
| 30 | Các giai đoạn thực thi | Numbered stages | **MERGE** → slide 29 | Redundant with pipeline |
| 31 | Quy trình huấn luyện | Training controls table | **MERGE** → experimental design | Fairness + controls together |
| 32 | Tái lập & so sánh công bằng | Fairness checklist | **MERGE** → experimental design | Overlaps 31, 33 |
| 33 | Thiết kế thực nghiệm | Locked protocol table | **MERGE** → experimental design | Duplicate of 31–32 |
| 34 | Chỉ số đánh giá | Metrics list | **MERGE** → metrics + selection | One slide |
| 35 | Khung kết quả (PENDING table) | Placeholder results | **REMOVE from main** | Weak PENDING-only slide |
| 36 | Kế hoạch: Confusion matrix | PENDING placeholder | **REMOVE from main** | Absorbed into analysis framework |
| 37 | Kế hoạch: Phân tích lỗi | PENDING placeholder | **REMOVE from main** | Absorbed into analysis framework |
| 38 | Trade-off (PENDING table) | PENDING placeholder | **REMOVE from main** | Absorbed into analysis framework |
| 39 | Tiến độ hiện tại | Completed vs pending | **KEEP** | Strong progress slide |
| 40 | Công việc tiếp theo | Next steps | **KEEP** | Execution plan |
| 41 | Hướng phát triển | Future work | **MOVE TO BACKUP** | Out of scope for progress report main |
| 42 | Cảm ơn & Q&A | Closing | **KEEP** | Required |
| 43 | Tài liệu tham khảo | References | **KEEP** (backup section) | Bibliography |

### Target main deck (post-revision, ~20 content slides)

| New # | Title | Source slides |
|-------|-------|---------------|
| 1 | Title | 1 |
| 2 | Mục lục | 2 |
| 3 | Bối cảnh và động lực | 3 |
| 4 | Phát biểu bài toán & câu hỏi trung tâm | 4–6 |
| 5 | Tổng quan dataset | 8 (+ brief from 9) |
| 6 | Toàn vẹn dữ liệu: duplicate & leakage | 7,10,11,15,16 (compressed) |
| 7 | Tập canonical & phân bố lớp | 12,17 |
| 8 | Pipeline thực nghiệm end-to-end | 29–30 |
| 9 | Khung so sánh ba mô hình | 22 |
| 10 | Custom CNN baseline | 24 |
| 11 | Transfer Learning hai giai đoạn | 25–26 |
| 12 | MobileNetV2 vs EfficientNetB0 | 23 |
| 13 | Thiết kế thực nghiệm & kiểm soát công bằng | 31–33,32 |
| 14 | Chỉ số đánh giá & chọn mô hình | 34 + policy |
| 15 | Tiến độ: hoàn thành vs chờ chạy | 39 |
| 16 | Khung phân tích kết quả sau full-mode | 35–38 (reframed, no PENDING grid) |
| 17 | Bước thực thi tiếp theo | 40 |
| 18 | Kết luận & nhận định hiện tại | **NEW** |
| 19 | Cảm ơn & Q&A | 42 |
| — | References + appendix | 43 + backup |

---

## B. Scientific consistency audit

| Item | Deck (pre-revision) | Authoritative source | Status |
|------|---------------------|----------------------|--------|
| Classes | 10 (9 disease + healthy) | CANONICAL_EDA_RUN | ✓ Consistent |
| Raw inventory | 11,000 files | EDA inventory | ✓ Consistent |
| Images after cleaning | 10,853 | split_summary.json | ✓ Consistent |
| Excluded duplicates | 147 | split_summary.json | ✓ Consistent |
| Train / val / test | 7,596 / 1,628 / 1,629 | CANONICAL_EDA_RUN | ✓ Consistent |
| Source groups in split | 9,822 | CANONICAL_EDA_RUN | ✓ Consistent |
| Unique source groups (inventory) | 9,828 (slide 11 backup text) | CANONICAL_EDA_RUN §7 | ✓ Note: 9,828 total parsed; 9,822 in final split |
| Leakage crossings | 0, PASS | split_validation_report | ✓ Consistent |
| Seeds | 42, 123, 2026 | TRAINING_PROTOCOL_v1 | ✓ Consistent |
| Primary metric | Mean test Macro F1 ± SD | MODEL_SELECTION_POLICY | ✓ Consistent |
| Augmentation | flip, ±10° rot, ±5% shift, ±10% zoom, ±10% contrast | TRAINING_PROTOCOL_v1 §6, data_pipeline.py | ✓ Consistent |
| Custom CNN params ~460K | Slide 24 | model_builders (deterministic if built) | ✓ Acceptable as architecture fact |
| Full-mode results | PENDING tables | RESULT_REGISTRY | ✓ No official full results registered |
| Smoke metrics in deck | Mentioned as excluded only | SMOKE_V1_3_EVIDENCE | ✓ No smoke numbers shown |
| Problem figure red circle | Implies lesion localization | User constraint | ✗ **Fix required** — classification only |
| RQ3/RQ4 references | Slides 23, 37 | Removed RQ slide earlier | △ Trim orphaned RQ labels |
| EfficientNet “chắc chắn tốt hơn” | Slide 23 “thường đạt độ chính xác cao hơn” | Progress report constraint | △ Soften to literature-oriented wording |
| Notebook EDA version | Slide 7: `v3` | Canonical `v3_1_1` | △ Fix to `v3_1_1` |

**Official full-mode results found:** None (`RESULT_REGISTRY.md` scientific table empty).

---

## C. Narrative audit

### Repeated information
- EDA summary table (slide 12) duplicates slides 15–17 numbers.
- Pipeline described in section 2 (EDA freeze), section 4 (execution), section 5 (experimental design).
- Fairness controls repeated on slides 31, 32, 33.
- Model overview table (22) overlaps MobileNet/EfficientNet detail slides (27–28).

### Implementation detail in main deck
- Slides 9, 14, 16, 18, 19: inventory paths, algorithm names, manifest file list — backup material.
- Slides 27–28: per-model epoch/LR tables — backup material.

### Weak transitions
- Jump from 15-slide EDA block to 7-slide methods without “therefore we train on frozen manifests.”
- Results section is 4 consecutive PENDING slides — breaks progress-report narrative.

### PENDING-only slides (remove from main)
- Slides 35–38: tables/boxes dominated by `\pending` — replace with one analysis-framework slide.

### Backup candidates (confirmed)
All items listed in user brief §4 plus slides 7, 9, 14, 16, 18–21, 27–28, 35–38, 41.

---

## D. Visual audit

| Slide / figure | Issue | Action |
|----------------|-------|--------|
| `dataset_class_distribution.png` | 45° diagonal labels, long class names | Regenerate with short horizontal labels |
| `split_class_distribution.png` | Same label issue | Regenerate with presentation-oriented labels |
| `problem_statement_pipeline.png` | Red circle + “vùng đốm” | Remove annotation; pure classification story |
| `sample_images_part1/2` | Large but OK in backup | Move to appendix only |
| Slide 35–38 tables | Tiny PENDING cells, low information | Remove from main |
| Slide 31–33 tables | `p{8.2cm}` dense text | Merge into one balanced slide |
| Slide 7 TikZ | Small `\scriptsize` nodes | Backup only |
| Overall text density | Part 2 avg 6–8 bullets | Compress to 3–5 bullets per main slide |

---

## E. Revision plan summary

1. Restructure `slides/01–06` per target 18–20 main frames.
2. Populate `slides/99-backup.tex` with moved EDA, model detail, sample images, preprocessing.
3. Replace results section with progress + analysis framework (no PENDING grids).
4. Add defensible conclusion slide.
5. Fix problem-statement figure (no localization annotation).
6. Improve class-distribution plots for slide readability.
7. Consolidate notebooks → `presentation_figures.ipynb` canonical; deprecate duplicate notebook.
8. Create `speaker_notes.md` (12–15 min) aligned to new order.
9. Compile, render pages, visual QA, `REVISION_REPORT.md`.

---

*Audit complete. Deck edits authorized to proceed.*
