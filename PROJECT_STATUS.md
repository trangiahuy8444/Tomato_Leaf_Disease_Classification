# PROJECT_STATUS.md

> Cập nhật lần cuối: 2026-07-11

---

## Restart (2026-07-11)

Dự án được làm lại từ đầu: gộp phạm vi Deep Learning + Computer Vision
thành một đề tài duy nhất, chuyển hẳn sang chạy trên **Kaggle Notebook**
(không còn Colab, không còn local GPU). Toàn bộ tài liệu governance/quy
trình cũ, các bản notebook trùng lặp, và artifact smoke-test trên Colab đã
được dọn bỏ — xem `CHANGELOG.md` để biết chi tiết những gì đã xóa.

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Đề tài thống nhất 2 môn | ✅ Đã chốt | "Ứng dụng Transfer Learning và so sánh các mô hình học sâu trong nhận diện và phân loại bệnh trên lá cà chua từ hình ảnh" |
| Dataset | ✅ Đã chốt | `kaustubhb999/tomatoleaf` trên Kaggle |
| Notebook scaffolding | ✅ Có sẵn (chưa chạy) | `00_kaggle_preflight.ipynb`, `01_dataset_eda.ipynb`, `02_custom_cnn.ipynb`, `03_mobilenetv2.ipynb`, `04_efficientnetb0.ipynb` |
| Kaggle preflight (K0–K4) | ⏳ Chưa chạy | Cần chạy `00_kaggle_preflight.ipynb` trên Kaggle trước tiên |
| EDA + manifest train/val/test | ⏳ Chưa chạy | `01_dataset_eda.ipynb` |
| Custom CNN (baseline) | ⏳ Chưa chạy | `02_custom_cnn.ipynb` |
| MobileNetV2 (transfer learning) | ⏳ Chưa chạy | `03_mobilenetv2.ipynb` |
| EfficientNetB0 (transfer learning) | ⏳ Chưa chạy | `04_efficientnetb0.ipynb` |
| So sánh mô hình | ⏳ Chưa bắt đầu | Cần kết quả thật từ cả 3 mô hình |
| Báo cáo/slide | 🔶 Giữ nguyên từ trước | Xem `reports/` — nội dung hiện vẫn theo tên đề tài cũ, cần rà soát/cập nhật lại theo tên đề tài thống nhất khi viết báo cáo cuối kỳ |

**Kết quả khoa học:** `CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.`

**Bước tiếp theo:** chạy `00_kaggle_preflight.ipynb` trên Kaggle để xác
minh môi trường/dataset, sau đó chạy `01_dataset_eda.ipynb` để tạo manifest
dùng chung cho ba notebook huấn luyện.
