# Ứng dụng Transfer Learning và so sánh các mô hình học sâu trong nhận diện và phân loại bệnh trên lá cà chua từ hình ảnh

Đồ án cuối kỳ dùng chung cho hai môn **Deep Learning** và **Computer
Vision** — Trường Đại học Sư phạm Thành phố Hồ Chí Minh, Khoa Công nghệ
Thông tin.

> **Trạng thái hiện tại:** dự án vừa được làm lại từ đầu (2026-07-11). Cấu
> trúc notebook đã có sẵn nhưng **chưa chạy trên Kaggle**, chưa có kết quả
> thực nghiệm thật. Xem `PROJECT_STATUS.md` để biết chi tiết.

## 1. Giới thiệu dự án

Dự án xây dựng và so sánh công bằng ba giải pháp phân loại ảnh lá cà chua
đa lớp (multiclass image classification): phân biệt lá khỏe mạnh và các
loại bệnh phổ biến trên lá cà chua, sử dụng ba kiến trúc mạng nơ-ron tích
chập (Convolutional Neural Network — CNN): một CNN tự xây dựng (Custom
CNN) làm baseline, và hai mô hình học chuyển giao (Transfer Learning) là
MobileNetV2 và EfficientNetB0.

Phạm vi hiện tại chỉ giới hạn ở bài toán phân loại ảnh (không Object
Detection/YOLO, không Segmentation, không ứng dụng web/mobile hoàn chỉnh).

## 2. Thành viên nhóm 2

1. KHMT836019 — Đỗ Minh Khánh Ngân
2. KHMT830612 — Trần Gia Huy
3. KHMT830626 — Nguyễn Tấn Phát

## 3. Dataset

[Tomato Leaf Disease Detection — Kaggle (kaustubhb999/tomatoleaf)](https://www.kaggle.com/datasets/kaustubhb999/tomatoleaf/data).

Toàn bộ pipeline chạy trên **Kaggle Notebook** với dataset được đính kèm
trực tiếp (`/kaggle/input/tomatoleaf`), **không** tải hoặc lưu trữ đầy đủ
trên máy local. Số lớp, số ảnh thật, và phân bố lớp thật sẽ được xác minh
trong `notebooks/01_dataset_eda.ipynb` khi notebook được chạy trên Kaggle.

## 4. Ba giải pháp so sánh

| Giải pháp | Vai trò | Ghi chú |
|---|---|---|
| Custom CNN | Baseline tự xây dựng | Conv2D + BatchNorm + ReLU + MaxPooling + Dropout + GAP/Flatten + Dense + Softmax |
| MobileNetV2 | Transfer Learning nhẹ | Pretrained ImageNet; feature extraction → fine-tuning một phần backbone |
| EfficientNetB0 | Giải pháp đề xuất chính | Pretrained ImageNet; compound scaling; feature extraction → fine-tuning |

EfficientNetB0 là giải pháp đề xuất chính nhưng **không** được tuyên bố là
tốt nhất trước khi có kết quả thực nghiệm thật từ đủ ba mô hình.

## 5. Cây thư mục dự án

```text
Tomato_Leaf_Disease_Classification/
├── README.md                      # File này
├── PROJECT_STATUS.md              # Trạng thái hiện tại
├── CHANGELOG.md                   # Lịch sử thay đổi
├── requirements.txt                # Thư viện dùng trên Kaggle / local dev
├── assets/                        # Logo trường (placeholder, xem assets/README.md)
├── notebooks/                     # Notebook Kaggle (00 → 04 + slide figures)
├── src/                           # Module Python dùng chung cho các notebook
├── reports/                       # Báo cáo/slide LaTeX (đề xuất, cuối kỳ, presentation)
└── exported_pdfs/                 # Bản PDF tập trung để tiện chia sẻ
```

## 6. Cách chạy trên Kaggle

Toàn bộ huấn luyện/fine-tuning/đánh giá chính thức chạy trên **Kaggle
Notebook** (GPU T4/P100), không chạy trên máy local. Local chỉ dùng cho
việc nhẹ: soạn notebook, kiểm tra JSON/cú pháp, biên dịch LaTeX.

Các bước cơ bản: tạo Kaggle Notebook mới → attach dataset
`kaustubhb999/tomatoleaf` → bật GPU accelerator → upload/copy nội dung
notebook tương ứng trong `notebooks/` → chạy tuần tự.

## 7. Thứ tự chạy notebook

```text
00_kaggle_preflight.ipynb   → kiểm tra môi trường/dataset trên Kaggle
01_dataset_eda.ipynb        → EDA + tạo manifest train/val/test dùng chung
02_custom_cnn.ipynb         → baseline, nhiều seed
03_mobilenetv2.ipynb        → transfer learning, nhiều seed
04_efficientnetb0.ipynb     → transfer learning, nhiều seed
```

Ba notebook huấn luyện (02–04) đều phải dùng đúng manifest do
`01_dataset_eda.ipynb` tạo ra — không tự chia dữ liệu riêng.

`presentation_figures.ipynb` và `presentation_problem_statement_figure.ipynb`
dùng để tạo hình minh họa cho `reports/final_presentation/`.

## 8. Cách biên dịch báo cáo (LaTeX/Beamer)

```bash
cd "reports/proposed_solution"
latexmk -pdf -xelatex proposed_solution_report.tex
latexmk -pdf -xelatex proposed_solution_slides.tex
```

## 9. Cách thêm logo trường

Xem `assets/README.md`. Tóm tắt: đặt file `assets/logo_hcmue.png`; LaTeX
sẽ tự hiển thị logo nhờ logic điều kiện, không cần sửa code.

## 10. Quy tắc không bịa kết quả

* Không bịa accuracy, loss, F1, thời gian huấn luyện, dung lượng model,
  confusion matrix, hoặc kết quả của các seed.
* Nếu chưa có kết quả Kaggle thật, mọi nơi liên quan phải ghi:
  `CHƯA CÓ KẾT QUẢ THỰC NGHIỆM — KHÔNG ĐƯỢC ĐIỀN SỐ LIỆU GIẢ.`
* Không kết luận mô hình tốt nhất trước khi có kết quả thật từ đủ ba mô
  hình.
