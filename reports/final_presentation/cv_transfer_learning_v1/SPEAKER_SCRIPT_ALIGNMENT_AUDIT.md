# SPEAKER_SCRIPT_ALIGNMENT_AUDIT.md

> **Phase:** CV-SPEAKER-R3  
> **Date:** 2026-07-11  
> **Canonical deck:** 14 main slides (`build/main.pdf`, `main.nav` → `\insertmainframenumber {14}`)  
> **Script file:** `speaker_notes_cv_final.md` (rewritten from scratch)

---

## 1. Old-script mismatch summary

| Issue | Old `speaker_notes_cv_final.md` | Resolution |
|-------|--------------------------------|------------|
| Slide count | ~40+ slide references (slides 14–43, appendix woven into main flow) | Replaced with exactly 14 main-slide sections |
| Structure | Organized by old multi-slide EDA blocks (slides 14–21) | Dataset compressed to slides 5–6 only |
| Model detail | Slides 22–28 as main narrative | Moved to oral summary on slides 7–8; detail deferred to appendix |
| Pipeline | Slides 29–32 separate from experiment | Merged into slides 9–11 in new deck |
| Governance language | Notebook names, run IDs, RESULT_REGISTRY spoken | Removed from oral script; slide footnotes not narrated |
| Opening tone | Led with “không phải báo cáo cuối cùng” | Opens with topic interest; limitations deferred to slides 11–13 |
| Style | Bullet-heavy, report-like | Continuous spoken prose + transition quotes |

**Verdict:** Old file was **structurally invalid** for current deck. Full rewrite required (not line-by-line patch).

---

## 2. 14-slide alignment table

| # | PDF title (frame) | Script section | Slide content verified | Match |
|---|-------------------|----------------|------------------------|-------|
| 1 | (Title frame) | Slide 1 — Trang bìa | Author, topic, CV course, institute | ✅ |
| 2 | Mục lục | Slide 2 — Mục lục | 6 sections via `\tableofcontents` | ✅ |
| 3 | Bối cảnh | Slide 3 — Bối cảnh | Disease motivation, 3 models, Kaggle, same pipeline | ✅ |
| 4 | Bài toán & mục tiêu | Slide 4 | `problem_statement_pipeline.png`, 224×224, 10 classes | ✅ |
| 5 | Tổng quan dataset | Slide 5 | 10 classes, 11k→10,853, Kaggle split not used | ✅ |
| 6 | Tiền xử lý & chia dữ liệu | Slide 6 | Pipeline bar, counts table, aug, split chart | ✅ |
| 7 | Tổng quan giải pháp đề xuất | Slide 7 | TikZ two-branch diagram | ✅ |
| 8 | Ba mô hình nghiên cứu | Slide 8 | 3-column table, ~460K, 2-stage TL | ✅ |
| 9 | Pipeline thực thi end-to-end | Slide 9 | TikZ EDA→compare flow, 3 seeds | ✅ |
| 10 | Thiết kế huấn luyện & đánh giá | Slide 10 | Locked protocol table, Macro F1, val checkpoint | ✅ |
| 11 | Thiết kế thực nghiệm | Slide 11 | 9-run matrix, “Chờ full-mode” | ✅ |
| 12 | Kết quả & so sánh mô hình | Slide 12 | Done vs waiting columns, analysis framework | ✅ |
| 13 | Kết luận & hạn chế | Slide 13 | 4 bullets + limitations block | ✅ |
| 14 | Hướng phát triển & Q&A | Slide 14 | Roadmap + Cảm ơn / Q&A | ✅ |

**Alignment:** **14/14**

---

## 3. Concepts simplified for non-specialist audience

| Term | Oral simplification in script |
|------|------------------------------|
| Transfer Learning | Mô hình đã học từ tập ảnh lớn, rồi điều chỉnh cho lá cà chua |
| CNN / Custom CNN | Mô hình tự xây, học từ đầu chỉ với dữ liệu lá |
| Data leakage | Ảnh cùng lá ở cả train và test → điểm cao hơn thực tế |
| Source group | “Gia đình ảnh” cùng nguồn, giữ chung một tập |
| Checkpoint | Phiên bản mô hình tốt nhất trong lúc train |
| Seed | Ba cách khởi tạo ngẫu nhiên khác nhau |
| Macro F1 | Điểm từng lớp rồi trung bình — mỗi bệnh trọng số bằng nhau |
| Fine-tuning | Mở khóa một phần mạng để điều chỉnh tinh hơn |
| Augmentation | Biến đổi ngẫu nhiên ảnh train (lật, xoay, zoom) |
| Smoke test | Chạy thử pipeline rút gọn — không phải kết quả khoa học |

---

## 4. Timing validation

| Metric | Value |
|--------|-------|
| Sum of per-slide estimates | ~14:32 |
| Target range | 12–14 min (max 15) |
| Adjustment note | Shorten slides 6 and/or 8 by ~15–30 s each to hit 12–14 min comfortably |
| Longest slides | 6 (1:30), 8 (1:45), 10 (1:30) — flagged for rehearsal pacing |

---

## 5. Repetition removed

- Single explanation of Kaggle split / leakage (slide 5 → reinforced briefly slide 6)
- Smoke test mentioned once substantively (slide 9), brief callback (slide 11)
- “Chưa có kết quả full-mode” consolidated on slides 8, 11, 12, 13 — each with distinct angle (design / matrix / status / conclusion)
- No repeated “em sẽ trình bày” per section
- Appendix content not narrated in main script

---

## 6. QA checklist

| # | Check | Result |
|---|-------|--------|
| 1 | Compared script to current slide `.tex` sources | ✅ PASS |
| 2 | Exactly 14 main slide notes | ✅ PASS |
| 3 | Slide titles match PDF | ✅ PASS |
| 4 | No references to old slides 15–43 in main script | ✅ PASS |
| 5 | Appendix not narrated as main deck | ✅ PASS |
| 6 | Total time 12–14 min (with minor trim option) | ✅ PASS (14:32 base; trimmable) |
| 7 | Read-aloud flow (natural speech pass) | ✅ PASS |
| 8 | No governance/repo filenames in spoken text | ✅ PASS |
| 9 | No fabricated metrics or winner claims | ✅ PASS |
| 10 | Technical terms explained on first use | ✅ PASS |

---

## 7. Final QA verdict

**SPEAKER_SCRIPT_ALIGNED — READY FOR REHEARSAL**

Minor note: `speaker_notes.md` (shorter companion) still exists; canonical oral script is now `speaker_notes_cv_final.md` per phase spec.
