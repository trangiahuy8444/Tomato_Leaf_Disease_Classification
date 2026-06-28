# PROJECT_PLAN.md — Kế hoạch dự án

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Trường | Trường Đại học Sư phạm Thành phố Hồ Chí Minh |
| Khoa | Khoa Công nghệ Thông tin |
| Môn học | Deep Learning |
| Giảng viên | TS. Lê Thanh Tùng |
| Học kỳ | Học kỳ 3 |
| Nhóm | Nhóm 2 |
| Đề tài | Nhận diện bệnh lá cà chua bằng học sâu: So sánh Custom CNN, MobileNetV2 và EfficientNetB0 |
| Dataset | [Tomato Leaf Disease Detection (Kaggle, kaustubhb999/tomatoleaf)](https://www.kaggle.com/datasets/kaustubhb999/tomatoleaf/data) |

## 2. Thành viên (giữ đúng thứ tự)

1. KHMT836019 — Đỗ Minh Khánh Ngân
2. KHMT830612 — Trần Gia Huy
3. KHMT830626 — Nguyễn Tấn Phát

## 3. Mục tiêu dự án

Xây dựng và so sánh công bằng ba giải pháp phân loại ảnh lá cà chua đa lớp
(multiclass image classification):

1. **Custom CNN** — baseline tự xây dựng, đóng vai trò mốc so sánh tối thiểu.
2. **MobileNetV2** — học chuyển giao (Transfer Learning) với backbone nhẹ,
   đại diện cho hướng triển khai trên thiết bị hạn chế tài nguyên.
3. **EfficientNetB0** — học chuyển giao với backbone dùng compound scaling,
   là giải pháp đề xuất chính nhưng phải được đánh giá công bằng, không
   được kết luận tốt nhất trước khi có kết quả thực nghiệm thật.

Phạm vi hiện tại: chỉ phân loại ảnh (không Object Detection, không YOLO,
không Segmentation, không ứng dụng web/mobile hoàn chỉnh).

## 4. Mốc thời gian

| Mốc | Ngày | Trạng thái |
|---|---|---|
| Bắt đầu dự án | 2026-06-21 | Hoàn tất khảo sát + khởi tạo cấu trúc |
| Báo cáo đề xuất giải pháp (proposed solution) | **Thứ Bảy, 27/06/2026** | Ưu tiên hàng đầu hiện tại |
| Tạo 6 notebook Colab | Sau báo cáo đề xuất | Chưa thực hiện |
| STOP CONDITION — chờ kết quả Colab thật | — | Chưa tới |
| Nhập & kiểm tra artifact thật | Khi người dùng cung cấp | Chưa tới |
| Hoàn thiện báo cáo cuối kỳ 15–20 trang | Sau khi có artifact đã kiểm tra | Chưa tới |
| Hoàn thiện slide cuối kỳ + tài liệu A–Z | Sau báo cáo cuối kỳ | Chưa tới |

## 5. Quy trình 6 giai đoạn

0. Khảo sát Project + tạo file quản trị (file này).
1. Tạo cấu trúc thư mục dự án.
2. Hoàn thành bộ báo cáo đề xuất (report + slide + script + Q&A).
3. Tạo 6 notebook Colab + module `src/`.
4. **STOP CONDITION** — dừng, chờ người dùng chạy Colab và cung cấp artifact.
5. Nhập và kiểm tra artifact thật (không tự điền số liệu thiếu).
6. Hoàn thiện báo cáo cuối kỳ, slide cuối kỳ, tài liệu A–Z, inference demo.

## 6. Nguyên tắc bất biến trong toàn dự án

* Không huấn luyện, fine-tune, hoặc đánh giá test chính thức trên máy local.
  Toàn bộ thực nghiệm chạy trên Google Colab. Xem chi tiết tại
  [[EXPERIMENT_RULES]].
* Không bịa số liệu (accuracy, loss, F1, thời gian huấn luyện, dung lượng
  model, confusion matrix, kết quả 3 seed...). Nếu chưa có kết quả thật,
  phải ghi rõ "CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ."
* Không chỉnh sửa, đổi tên, di chuyển hoặc xóa các file đã có sẵn trong
  `Deep Learning/` (ví dụ `01_session01_introduction_numpy_practice.ipynb`,
  `02_session02_neural_network_backprop_keras_mnist.ipynb`,
  `gnn_1_month_learning_plan/`). Toàn bộ dự án nằm trong thư mục mới
  `Tomato_Leaf_Disease_Classification/`.
* Mọi quyết định kỹ thuật không hiển nhiên phải ghi vào
  [[DECISION_LOG]].

## 7. Liên kết tài liệu quản trị

* [[EXPERIMENT_RULES]] — quy tắc thực thi và so sánh công bằng.
* [[DECISION_LOG]] — log quyết định kỹ thuật.
* `RESULT_REGISTRY.md` — sẽ tạo khi có artifact thật (Giai đoạn 5).
* `CHECKPOINTS.md` — sẽ tạo khi theo dõi tiến độ chi tiết hơn.
