# colab_artifacts/README.md

Thư mục này chứa **artifact thật** được tải về từ Google Colab sau khi
chạy các notebook huấn luyện/so sánh/inference. Hiện tại các thư mục con
đang **trống** (chỉ là khung sẵn) vì chưa có thí nghiệm nào được chạy.

## Cấu trúc

```text
colab_artifacts/
├── manifests/        # train/val/test manifest + class_mapping.json từ 00_dataset_eda.ipynb
├── custom_cnn/        # artifact từ 01_custom_cnn.ipynb (3 seed)
├── mobilenetv2/        # artifact từ 02_mobilenetv2.ipynb (3 seed)
├── efficientnetb0/      # artifact từ 03_efficientnetb0.ipynb (3 seed)
├── comparison/        # output từ 04_model_comparison.ipynb (đọc lại, không train)
└── inference/        # ảnh demo + kết quả từ 05_inference_demo.ipynb
```

## Quy tắc đặt tên file (áp dụng thống nhất cho `custom_cnn/`, `mobilenetv2/`,
`efficientnetb0/`)

Xem schema artifact đầy đủ tại Mục 19 của master prompt và tại
`documentation/RESULT_IMPORT_GUIDE.md`. Tối thiểu mỗi mô hình phải có:

```text
config.json
environment.json
seed_results.csv
summary_results.json
training_history_seed_{42,123,2026}.csv
classification_report_seed_{42,123,2026}.csv
confusion_matrix_seed_{42,123,2026}.csv
best_model_seed_{42,123,2026}.keras
training_curves_seed_{42,123,2026}.png
confusion_matrix_seed_{42,123,2026}.png
run_log.txt
```

## Quy tắc nhập artifact

* Không tự điền số liệu thiếu nếu một file/seed bị thiếu — báo lỗi rõ ràng.
* Mỗi artifact phải được đăng ký vào `00_governance/RESULT_REGISTRY.md`
  trước khi được dùng trong báo cáo cuối kỳ.
* Xem `documentation/RESULT_IMPORT_GUIDE.md` để biết quy trình nhập chi
  tiết.
