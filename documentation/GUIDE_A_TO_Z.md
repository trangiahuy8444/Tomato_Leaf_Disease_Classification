# GUIDE_A_TO_Z.md

> **TRẠNG THÁI: SKELETON — chưa hoàn thiện.** Tài liệu giải thích đầy đủ 50
> khái niệm (Mục 16 master prompt) sẽ được viết ở Giai đoạn 3 (sau khi
> notebook/`src/` tồn tại để liên kết cụ thể) và hoàn thiện ở Giai đoạn 6
> (sau khi có báo cáo cuối kỳ + slide để trỏ chương/slide tương ứng).
>
> Lý do chưa viết đầy đủ ngay: tài liệu này bắt buộc phải "liên kết cụ thể
> đến notebook, tên section, tên hàm, tên file artifact, chương trong báo
> cáo, slide tương ứng" — các đích liên kết này (đặc biệt chương báo cáo
> cuối kỳ và file artifact) chưa tồn tại ở Giai đoạn 1.

## Dự kiến cấu trúc (50 mục theo Mục 16 master prompt)

Nhóm 1 — Bài toán & dữ liệu ảnh (mục 1–4): bài toán nhận diện bệnh lá cà
chua, biểu diễn ảnh số, pixel, kênh RGB.

Nhóm 2 — Nền tảng Machine Learning / Deep Learning (mục 5–9): Machine
Learning, Deep Learning, Neural Network, CNN, kernel/filter.

Nhóm 3 — Các khối xây dựng CNN (mục 10–16): convolution, feature map,
pooling, ReLU, Batch Normalization, Dropout, Softmax.

Nhóm 4 — Huấn luyện mô hình (mục 17–23): cross-entropy, epoch, batch size,
learning rate, optimizer, overfitting, underfitting.

Nhóm 5 — Transfer Learning & kiến trúc backbone (mục 24–30): data
augmentation, Transfer Learning, feature extraction, fine-tuning,
MobileNetV2, EfficientNetB0, vì sao cần Custom CNN.

Nhóm 6 — Thiết kế thực nghiệm & đánh giá (mục 31–40): train/val/test, data
leakage, accuracy, precision, recall, F1, macro/weighted, confusion matrix,
seed, vì sao chạy nhiều seed.

Nhóm 7 — Hướng dẫn thực hành (mục 41–50): mở Colab, bật GPU, chạy notebook,
tải dataset, lưu kết quả, tải artifact, đọc training curve, dự đoán ảnh
mới, xử lý lỗi thường gặp, đối chiếu code với báo cáo.

## Cách viết tiếp (khi đến Giai đoạn 3/6)

1. Với mỗi mục, viết giải thích bằng ngôn ngữ cơ bản, trực quan (theo yêu
   cầu của người dùng — học viên cao học mới bắt đầu Deep Learning), trích
   dẫn học thuật khi liên quan, không dùng phép ẩn dụ mơ hồ.
2. Thêm dòng liên kết cụ thể: notebook + tên cell/section, tên hàm trong
   `src/`, tên file artifact, số chương báo cáo, số slide.
3. Cập nhật bảng trong `documentation/CODE_REPORT_CROSS_REFERENCE.md`
   tương ứng.
4. Sau khi đầy đủ, biên dịch thêm bản `GUIDE_A_TO_Z.pdf` qua
   `GUIDE_A_TO_Z.tex` (skeleton riêng).
