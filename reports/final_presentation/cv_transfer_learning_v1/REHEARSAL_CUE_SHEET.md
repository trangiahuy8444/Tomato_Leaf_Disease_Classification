# REHEARSAL_CUE_SHEET.md

> **Mục đích:** Phụ lục luyện tập ngắn — không thay thế kịch bản đầy đủ (`speaker_notes_cv_final.md`)  
> **Thời lượng mục tiêu:** 12–14 phút

---

## Slide 1 — Trang bìa | **0:30**

**Mở:** Chào + tên + đề tài CV — phân loại bệnh lá, so sánh CNN từ đầu vs Transfer Learning.

**3 ý:** (1) Ảnh lá → nhãn bệnh (2) Ba mô hình (3) So sánh công bằng

**Nối:** → Sáu phần trình bày.

---

## Slide 2 — Mục lục | **0:30**

**Mở:** Một câu — từ bài toán → dữ liệu → mô hình → pipeline → thí nghiệm → kết luận.

**3 ý:** (1) Bối cảnh (2) Dữ liệu + mô hình (3) Thí nghiệm + hướng mở

**Nối:** → Bối cảnh thực tế.

---

## Slide 3 — Bối cảnh | **0:58**

**Mở:** Lá bệnh khó nhận bằng mắt — có thể tự động hóa bằng ảnh?

**3 ý:** (1) Bệnh ảnh hưởng năng suất (2) Ba hướng so sánh (3) Cùng dataset, cùng pipeline

**Nối:** → Cụ thể hóa bài toán phân loại ảnh.

---

## Slide 4 — Bài toán & mục tiêu | **0:58**

**Mở:** Chỉ sơ đồ — ảnh 224×224 vào, một nhãn trong 10 lớp ra.

**3 ý:** (1) Phân loại đa lớp, không khoanh vùng (2) 9 bệnh + khỏe (3) So sánh học từ đầu vs TL

**Nối:** → Dữ liệu là bước tiếp theo.

---

## Slide 5 — Tổng quan dataset | **1:05**

**Mở:** Kaggle, 10 lớp, 11.000 file → 10.853 sau làm sạch.

**3 ý:** (1) RGB 256×256 gốc (2) Không dùng split Kaggle (3) Ví dụ ảnh cùng lá ở train + test = điểm ảo

**Nối:** → Quan trọng là cách chia, không chỉ số lượng.

---

## Slide 6 — Tiền xử lý & chia dữ liệu | **1:10** ⏱ chậm

**Mở:** Vấn đề chính = tránh biến thể cùng ảnh ở nhiều tập — không chỉ chia 70/15/15.

**3 ý:** (1) Gom “gia đình ảnh”, chia theo nhóm (2) ~10.853 → ~7.6k / ~1.6k / ~1.6k, 0 crossing (3) Resize 224, aug chỉ train, split cố định cho 3 mô hình

**Nối:** → Phân bố lớp sau khi chia.

---

## Slide 7 — Phân bố lớp theo tập chia | **0:40**

**Mở:** Mười lớp cân bằng giữa train / val / test — chỉ biểu đồ, không đọc từng cột.

**3 ý:** (1) Kiểm tra đại diện lớp (2) Không lớp nào thiếu ở test (3) Bổ sung cho kiểm soát leakage

**Nối:** → Học từ đầu hay tận dụng kiến thức sẵn?

---

## Slide 8 — Tổng quan giải pháp | **1:15**

**Mở:** Chỉ sơ đồ hai nhánh — Custom CNN vs Transfer Learning.

**3 ý:** (1) Học từ đầu = baseline (2) TL = ImageNet rồi điều chỉnh (3) TL hai giai đoạn: đóng băng → fine-tune

**Nối:** → Ba mô hình cụ thể.

---

## Slide 9 — Ba mô hình nghiên cứu | **1:15**

**Mở:** Ba vai trò — baseline / TL nhẹ / TL cân bằng; không giảng kiến trúc sâu.

**3 ý:** (1) Custom CNN = học từ đầu (2) MobileNetV2 nhẹ, EfficientNetB0 hiệu năng (3) TL 2 giai đoạn; chưa kết luận thắng thua

**Nối:** → Cùng pipeline mới so sánh được.

---

## Slide 10 — Pipeline end-to-end | **1:15**

**Mở:** Đi sơ đồ trái → phải: EDA → manifest → 3 mô hình → checkpoint → test → gộp seed.

**3 ý:** (1) Val chọn checkpoint (2) Test 1 lần/seed (3) Smoke PASS — không dùng số smoke

**Nối:** → Nguyên tắc công bằng chi tiết.

---

## Slide 11 — Huấn luyện & đánh giá | **1:05**

**Mở:** Protocol khóa trước — không đọc lại bảng cấu hình.

**3 ý:** (1) Train → val chọn checkpoint → test sau (2) Macro F1 ± SD = chỉ số chính (3) Accuracy, weighted F1 bổ sung

**Nối:** → Ma trận 3×3 thí nghiệm.

---

## Slide 12 — Thiết kế thực nghiệm | **1:08**

**Mở:** 9 runs = 3 mô hình × 3 seed — thiết kế, chưa phải kết quả.

**3 ý:** (1) Ma trận “chờ full-mode” (2) Mục tiêu: trung bình + độ ổn định (3) Smoke = kiểm tra kỹ thuật

**Nối:** → Đã xong gì, còn gì?

---

## Slide 13 — Kết quả & so sánh | **0:55**

**Mở:** Nền tảng xong — chưa có bảng xếp hạng; không mô tả “hai cột”.

**3 ý:** (1) Data + protocol + smoke OK (2) Chờ 9 full-mode runs (3) Khung 5 bước phân tích sau khi có số

**Nối:** → Kết luận mức phương pháp.

---

## Slide 14 — Kết luận & hạn chế | **1:08**

**Mở:** Ba kết luận được bảo vệ — chưa kết luận mô hình thắng.

**3 ý:** (1) Split canonical OK (2) Protocol công bằng (3) Pipeline sẵn sàng; hạn chế: Kaggle, không tự chụp thực địa, chưa Grad-CAM

**Nối:** → Hướng phát triển.

---

## Slide 15 — Hướng phát triển | **0:35**

**Mở:** Full-mode → lỗi + Grad-CAM → nén mobile; domain shift chỉ nếu có dataset khác.

**3 ý:** (1) 9 runs + kết quả (2) Grad-CAM (3) Không tự chụp thực địa (đô thị) — hạn chế thực tế

**Nối:** → Cảm ơn.

---

## Slide 16 — Cảm ơn & Q&A | **0:20**

**Mở:** Cảm ơn + sẵn sàng Q&A.

**3 ý:** — (slide kết)

**Nối:** — (kết thúc)

---

## Tổng thời gian

| Nhóm | Slides | ~Thời gian |
|------|--------|------------|
| Mở đầu | 1–2 | 1:00 |
| Bối cảnh | 3–4 | 1:56 |
| Dữ liệu | 5–7 | 2:55 |
| Giải pháp | 8–9 | 2:30 |
| Pipeline | 10–11 | 2:20 |
| Thí nghiệm | 12–13 | 2:03 |
| Kết luận | 14–16 | 2:03 |
| **Tổng** | **16** | **~14:47** |
