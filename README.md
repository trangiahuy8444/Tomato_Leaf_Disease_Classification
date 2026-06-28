# Nhận diện bệnh lá cà chua bằng học sâu: So sánh Custom CNN, MobileNetV2 và EfficientNetB0

Dự án cuối kỳ môn Deep Learning — Trường Đại học Sư phạm Thành phố Hồ Chí
Minh, Khoa Công nghệ Thông tin, Học kỳ 3. Giảng viên hướng dẫn: TS. Lê
Thanh Tùng.

> **Trạng thái hiện tại:** đang ở Giai đoạn 1 (tạo cấu trúc dự án). Chưa có
> kết quả thực nghiệm thật. Xem `PROJECT_STATUS.md` để biết chi tiết.

## 1. Giới thiệu dự án

Dự án xây dựng và so sánh công bằng ba giải pháp phân loại ảnh lá cà chua
đa lớp (multiclass image classification): phân biệt lá khỏe mạnh và các
loại bệnh phổ biến trên lá cà chua, sử dụng ba kiến trúc mạng nơ-ron tích
chập (Convolutional Neural Network — CNN): một CNN tự xây dựng (Custom
CNN) làm baseline, và hai mô hình học chuyển giao (Transfer Learning) là
MobileNetV2 và EfficientNetB0.

Phạm vi hiện tại chỉ giới hạn ở bài toán phân loại ảnh (không Object
Detection/YOLO, không Segmentation, không ứng dụng web/mobile hoàn chỉnh —
các hướng này được ghi nhận trong phần Hướng phát triển tương lai của báo
cáo cuối kỳ).

## 2. Thành viên nhóm 2

1. KHMT836019 — Đỗ Minh Khánh Ngân
2. KHMT830612 — Trần Gia Huy
3. KHMT830626 — Nguyễn Tấn Phát

## 3. Dataset

[Tomato Leaf Disease Detection — Kaggle (kaustubhb999/tomatoleaf)](https://www.kaggle.com/datasets/kaustubhb999/tomatoleaf/data).
Dataset được tải trực tiếp trong Google Colab (KaggleHub hoặc Kaggle API),
**không** tải hoặc lưu trữ đầy đủ trên máy local. Số lớp, số ảnh thật, và
phân bố lớp thật sẽ được xác minh trong `notebooks/00_dataset_eda.ipynb`
khi notebook đó được chạy trên Colab (không giả định trước cấu trúc thư
mục cụ thể của dataset).

## 4. Ba giải pháp so sánh

| Giải pháp | Vai trò | Ghi chú |
|---|---|---|
| Custom CNN | Baseline tự xây dựng | Conv2D + BatchNorm + ReLU + MaxPooling + Dropout + GAP/Flatten + Dense + Softmax |
| MobileNetV2 | Transfer Learning nhẹ | Pretrained ImageNet; feature extraction → fine-tuning một phần backbone |
| EfficientNetB0 | Giải pháp đề xuất chính | Pretrained ImageNet; compound scaling; feature extraction → fine-tuning |

EfficientNetB0 là giải pháp đề xuất chính nhưng **không** được tuyên bố là
tốt nhất trước khi có kết quả thực nghiệm thật từ `04_model_comparison.ipynb`.

## 5. Cây thư mục dự án

```text
Tomato_Leaf_Disease_Classification/
├── README.md                      # File này
├── PROJECT_STATUS.md              # Trạng thái hiện tại, cập nhật theo giai đoạn
├── CHANGELOG.md                   # Lịch sử thay đổi
├── requirements_colab.txt         # Thư viện dùng trên Colab
├── environment_local_notes.md     # Minh bạch về môi trường local vs. sandbox Claude
│
├── 00_governance/                 # Kế hoạch, quy tắc, log quyết định, đăng ký kết quả
├── assets/                        # Logo trường (placeholder, xem assets/README.md)
├── notebooks/                     # 6 notebook Colab (00 → 05)
├── src/                           # Module Python dùng chung cho các notebook
├── colab_artifacts/                # Artifact thật tải về từ Colab (trống ở giai đoạn này)
├── reports/
│   ├── proposed_solution/         # Báo cáo đề xuất (hạn 27/06/2026)
│   ├── final_report/              # Báo cáo cuối kỳ 15–20 trang (sau khi có kết quả thật)
│   └── final_presentation/        # Slide cuối kỳ (sau khi có kết quả thật)
├── documentation/                  # GUIDE_A_TO_Z, cross-reference, hướng dẫn Colab
└── exported_pdfs/                 # Bản PDF tập trung để tiện chia sẻ
```

## 6. Cách chạy trên Google Colab

Toàn bộ huấn luyện/fine-tuning/đánh giá chính thức chạy trên Google Colab,
**không** chạy trên máy local (xem `00_governance/EXPERIMENT_RULES.md`).
Hướng dẫn chi tiết từng bước (bật GPU, tải dataset, mount Drive, tải
artifact) sẽ được cung cấp đầy đủ tại STOP CONDITION — ngay sau khi 6
notebook được tạo xong (Giai đoạn 3) — trong
`documentation/COLAB_RUN_GUIDE.md`.

## 7. Thứ tự chạy notebook

```text
00_dataset_eda.ipynb        → tạo manifest train/val/test dùng chung
01_custom_cnn.ipynb         → 3 seed
02_mobilenetv2.ipynb        → 3 seed
03_efficientnetb0.ipynb     → 3 seed
04_model_comparison.ipynb   → chỉ đọc artifact thật, không train lại
05_inference_demo.ipynb     → chỉ dùng sau khi 04 đã phân tích kết quả thật
```

Ba notebook huấn luyện (01–03) đều phải dùng đúng manifest do
`00_dataset_eda.ipynb` tạo ra — không tự chia dữ liệu riêng.

## 8. Cách tải kết quả (artifact) về

Mỗi notebook huấn luyện có cell export artifact, cho phép lưu vào Google
Drive (`/content/drive/MyDrive/Tomato_Leaf_Disease_Classification/`) hoặc
nén ZIP để tải xuống. Chi tiết: `documentation/RESULT_IMPORT_GUIDE.md` và
`colab_artifacts/README.md`.

## 9. Cách biên dịch báo cáo (LaTeX/Beamer)

```bash
# Ví dụ với báo cáo đề xuất (sau khi Giai đoạn 2 hoàn tất)
cd "reports/proposed_solution"
latexmk -pdf -xelatex proposed_solution_report.tex
latexmk -pdf -xelatex proposed_solution_slides.tex
```

Các file `.tex` dùng style **fallback** tự thiết kế (xem
`00_governance/DECISION_LOG.md`, mục 2026-06-21) vì chưa có template SOP
gốc của người dùng tại `Claude/Skill/Template/`.

## 10. Cách thêm logo trường

Xem `assets/README.md`. Tóm tắt: đặt file `assets/logo_hcmue.png`; LaTeX
sẽ tự hiển thị logo nhờ logic điều kiện, không cần sửa code.

## 11. Trạng thái hiện tại

Xem `PROJECT_STATUS.md` (cập nhật theo từng giai đoạn) và
`00_governance/CHECKPOINTS.md`.

## 12. Quy tắc không chạy thí nghiệm local

* Không tải toàn bộ dataset, không huấn luyện, không fine-tune, không chạy
  test chính thức trên máy local.
* Local (conda `ML` hoặc sandbox của Claude) chỉ dùng cho việc nhẹ: tạo
  file, soạn notebook, kiểm tra JSON/cú pháp, biên dịch LaTeX.
* Chi tiết đầy đủ: `00_governance/EXPERIMENT_RULES.md`.

## 13. Quy tắc không bịa kết quả

* Không bịa accuracy, loss, F1, thời gian huấn luyện, dung lượng model,
  confusion matrix, hoặc kết quả của 3 seed.
* Nếu chưa có kết quả Colab thật, mọi nơi liên quan phải ghi:
  `CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.`
* Mọi số liệu trong báo cáo cuối kỳ phải truy vết được về artifact thật,
  đăng ký tại `00_governance/RESULT_REGISTRY.md`.
* Không kết luận mô hình tốt nhất trước khi `04_model_comparison.ipynb` có
  kết quả thật từ đủ 3 seed cho cả ba mô hình.
