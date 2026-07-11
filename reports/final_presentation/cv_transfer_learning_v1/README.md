# Final CV Presentation — Transfer Learning Comparison

> **Version:** cv_transfer_learning_v1 (2026-07-10)  
> **Format:** HCMUE Beamer theme + `\maketitle`  
> **Does NOT overwrite:** `reports/presentation_custom_cnn/` (midterm)

## Compile

Tất cả file tạm và PDF nằm trong **`build/`** nhờ `.latexmkrc`.

```bash
cd reports/final_presentation/cv_transfer_learning_v1
latexmk -pvc main.tex
```

**Dàn ý 6 phần:** Bối cảnh & Bài toán → Dataset & Tiền xử lý → Giải pháp đề xuất → Pipeline thực thi → Thực nghiệm & So sánh → Kết luận & Hướng mở

**Output:** `build/main.pdf`

Dọn file tạm:

```bash
latexmk -c main.tex    # aux trong build/
latexmk -C main.tex    # xóa cả build/main.pdf
```

## Backup slides

File `slides/99-backup.tex` chứa slide **dự phòng** cho Q&A (bảng hyperparameter, protocol chi tiết, …). Với **báo cáo tiến độ**, các slide đó đã comment — chỉ giữ **Tài liệu tham khảo**. Bỏ comment khi cần trình bày chi tiết kỹ thuật sau full run.

## Notes

- Quantitative results = `PENDING_OFFICIAL_FULL_RUN_RESULTS` (no smoke metrics)
- Speaker notes: `speaker_notes_cv_final.md`
