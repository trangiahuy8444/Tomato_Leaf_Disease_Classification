# Speaker notes — Báo cáo tiến độ CV (Transfer Learning)

**Target duration:** 12–15 phút  
**Main slides:** 14 (không tính phụ lục)  
**Pace:** ~45–65 giây/slide chính; dài hơn ở slide tiền xử lý, thiết kế huấn luyện và kết quả.

## Timing table

| Section | Slides | Target | Cumulative |
|---------|--------|--------|------------|
| Mở đầu | 1–2 | 1:00 | 1:00 |
| Bối cảnh & bài toán | 3–4 | 2:30 | 3:30 |
| Dataset & tiền xử lý | 5–6 | 2:30 | 6:00 |
| Giải pháp đề xuất | 7–8 | 2:30 | 8:30 |
| Pipeline & huấn luyện | 9–10 | 2:00 | 10:30 |
| Thực nghiệm & kết quả | 11–12 | 2:00 | 12:30 |
| Kết luận & Q&A | 13–14 | 2:30 | 15:00 |

---

## Slide 1 — Trang bìa

**Nói:** Giới thiệu đề tài phân loại bệnh lá cà chua, so sánh Custom CNN và hai mô hình Transfer Learning. Đây là báo cáo tiến độ — chưa có kết quả full-mode chính thức.

**Chuyển:** Mục lục sáu phần.

---

## Slide 2 — Mục lục

**Nói:** Trình bày theo sáu phần: bối cảnh & bài toán, dataset & tiền xử lý, giải pháp đề xuất, pipeline thực thi, thực nghiệm & so sánh, kết luận & hướng mở.

**Chuyển:** Bắt đầu với bối cảnh.

---

## Slide 3 — Bối cảnh

**Nói:** Bệnh lá cà chua ảnh hưởng năng suất; phân loại ảnh tự động hỗ trợ chẩn đoán sớm. Em so sánh ba hướng trên cùng dataset Kaggle và cùng pipeline — không kết luận trước khi có số liệu.

**Chuyển:** Sang bài toán và mục tiêu.

---

## Slide 4 — Bài toán & mục tiêu

**Chỉ slide:** ảnh minh hoạ luồng phân loại — ảnh lá RGB, học đặc trưng, một nhãn trong 10 lớp. **Không** phải phát hiện vị trí đốm.

**Nói:** Đầu vào ảnh 224×224, đầu ra một nhãn bệnh hoặc khỏe. Câu hỏi trung tâm: Transfer Learning có cải thiện so với CNN from-scratch không, và mô hình nào cân bằng hiệu năng–chi phí?

**Chuyển:** Chuyển sang phần dữ liệu.

---

## Slide 5 — Tổng quan dataset

**Nói:** Nguồn Kaggle tomatoleaf, 10 lớp, 11.000 ảnh decode OK, sau làm sạch còn 10.853. **Quan trọng:** không dùng split train/val gốc của Kaggle vì có nguy cơ ảnh augment cùng nguồn nằm ở cả train lẫn val — gây rò rỉ. EDA canonical chạy bằng notebook v3_1_1.

**Chuyển:** Tiền xử lý và cách chia dữ liệu.

---

## Slide 6 — Tiền xử lý & chia dữ liệu

**Nói (dài hơn):** Pipeline: decode → lọc trùng SHA256 → gom nhóm nguồn → chia 70/15/15 theo **nhóm** (không tách nhóm) → kiểm leakage → đóng băng manifest. Train 7.596, val 1.628, test 1.629; 147 ảnh trùng byte bị loại; **0** nhóm nguồn xuyên split. Resize 224×224; augmentation chỉ trên train. Đây là điểm then chốt để so sánh mô hình công bằng.

**Chuyển:** Sang giải pháp đề xuất.

---

## Slide 7 — Tổng quan giải pháp đề xuất

**Nói:** Hai nhánh: Custom CNN học từ đầu và Transfer Learning dùng backbone ImageNet. Cả hai cùng đầu ra 10 lớp, cùng manifest và protocol đánh giá.

**Chuyển:** Ba mô hình cụ thể.

---

## Slide 8 — Ba mô hình nghiên cứu

**Nói:** Custom CNN ~460K tham số làm baseline. MobileNetV2 đại diện nhánh nhẹ; EfficientNetB0 dùng compound scaling — hướng hiệu năng. **Nhấn mạnh:** chưa có số liệu thực nghiệm để kết luận mô hình nào thắng.

**Chuyển:** Pipeline thực thi.

---

## Slide 9 — Pipeline thực thi end-to-end

**Nói:** Từ EDA đến so sánh Macro F1 qua 3 seed. Smoke test đã PASS — chứng minh pipeline chạy được — nhưng **không** đưa số smoke vào báo cáo khoa học.

**Chuyển:** Thiết kế huấn luyện và đánh giá.

---

## Slide 10 — Thiết kế huấn luyện & đánh giá

**Nói (dài hơn):** Manifest đóng băng, batch 32, Adam, early stopping patience 10 theo val loss. Ba seed 42, 123, 2026 giống nhau cho cả ba mô hình. Chỉ số chính: mean test Macro F1 ± SD. Test đánh giá đúng một lần mỗi seed sau khi checkpoint đã cố định.

**Chuyển:** Thiết kế thực nghiệm.

---

## Slide 11 — Thiết kế thực nghiệm

**Nói:** Ma trận 9 runs: 3 mô hình × 3 seed. Đây là thiết kế đã khóa — tất cả đang chờ full-mode. Smoke PASS chỉ xác thực kỹ thuật, không phải kết quả khoa học.

**Chuyển:** Kết quả và so sánh.

---

## Slide 12 — Kết quả & so sánh mô hình

**Nói:** Đã xong: EDA, manifest, kiểm leakage, protocol, smoke PASS. Chưa xong: full-mode 3×3 runs và số liệu chính thức. Khi có artifact, sẽ phân tích theo khung: Macro F1 ± SD, chỉ số từng lớp, confusion matrix, lỗi, trade-off. RESULT_REGISTRY chưa có dòng full-mode.

**Chuyển:** Kết luận.

---

## Slide 13 — Kết luận & hạn chế

**Nói:** Ba nhận định được bảo vệ: (1) tập chia canonical kiểm soát leakage, (2) protocol so sánh công bằng đã khóa, (3) pipeline smoke-validated. **Chưa** kết luận mô hình tốt nhất. Hạn chế: chưa có số liệu test, chưa đánh giá domain shift, chưa có Grad-CAM.

**Chuyển:** Hướng phát triển và Q&A.

---

## Slide 14 — Hướng phát triển & Q&A

**Nói:** Tiếp theo: chạy full-mode 9 runs, Grad-CAM, ảnh thực địa, nén mô hình mobile. Cảm ơn. Sẵn sàng trả lời chi tiết EDA / hyperparameter từ slide phụ lục nếu được hỏi.

---

## Phụ lục (nếu Q&A)

- Chi tiết EDA, toàn vẹn dữ liệu, TL hai giai đoạn, ảnh mẫu, bảng hyperparameter: slides phụ lục sau slide 14.
- Không trích số liệu smoke hoặc PENDING như kết quả khoa học.
