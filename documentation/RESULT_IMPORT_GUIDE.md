# RESULT_IMPORT_GUIDE.md — Cách cung cấp artifact thật cho Claude kiểm tra

> **TRẠNG THÁI: Đã viết phần nhập artifact của Notebook 00 (Giai đoạn 3A).**
> Phần nhập artifact huấn luyện mô hình (Notebook 01–05, Giai đoạn 3B/5)
> dùng cùng nguyên tắc ở Mục 1–2 dưới đây, áp dụng cho cấu trúc file đã
> định nghĩa ở [[ARTIFACT_SCHEMA]] và `colab_artifacts/README.md`.

## 1. Nguyên tắc chung (áp dụng cho mọi giai đoạn nhập artifact)

1. Claude **không tự tải dataset hoặc tự chạy notebook training** — mọi
   artifact thật phải do người dùng tải về từ Colab rồi đặt vào đúng vị trí
   trong thư mục dự án (hoặc cung cấp trực tiếp cho Claude qua workspace).
2. Claude **không tự điền số liệu thiếu** nếu một file/artifact bị thiếu —
   sẽ báo lỗi rõ ràng và yêu cầu người dùng chạy lại/tải lại phần thiếu.
3. Trước khi artifact được dùng trong bất kỳ báo cáo/slide nào, Claude xác
   minh: (a) đúng tên file theo schema đã định nghĩa; (b) các giá trị
   checksum trong `artifact_checksums.json` khớp với file thật; (c) các
   báo cáo kiểm tra leakage/split (`split_validation_report.json`) ghi
   `"status": "PASS"`. Nếu bất kỳ điều kiện nào không thoả, Claude dừng và
   báo cho người dùng — không "linh hoạt" bỏ qua.
4. Mọi artifact dùng trong báo cáo cuối kỳ phải được đăng ký vào
   `00_governance/RESULT_REGISTRY.md` (sẽ kích hoạt đầy đủ ở Giai đoạn 5).

## 2. Quy trình nhập artifact Notebook 00 (Giai đoạn 3A → 4)

### Bước 1 — Tải artifact về máy

Sau khi chạy `00_dataset_eda.ipynb` bằng "Runtime → Run all" trên Colab
(xem [[COLAB_RUN_GUIDE]]):

* Nếu `USE_GOOGLE_DRIVE = True`: artifact đã nằm sẵn trong
  `Google Drive/MyDrive/Tomato_Leaf_Disease_Classification/colab_artifacts/manifests/`.
  Đồng bộ thư mục này về máy (qua Google Drive desktop app, hoặc tải từng
  file/thư mục qua trình duyệt).
* Nếu `USE_GOOGLE_DRIVE = False`: notebook đã tạo một file ZIP (ví dụ
  `tomato_eda_artifacts.zip`) và tự kích hoạt tải về máy qua
  `google.colab.files.download(...)`. Giải nén file ZIP này.

### Bước 2 — Đặt artifact vào đúng vị trí trong thư mục dự án

Sao chép (không di chuyển nếu chưa chắc) toàn bộ nội dung đã tải về vào:

```text
Tomato_Leaf_Disease_Classification/colab_artifacts/manifests/
```

Giữ đúng tên file như notebook đã xuất — không đổi tên, không gộp file.

### Bước 3 — Yêu cầu Claude kiểm tra

Báo cho Claude (trong cuộc trò chuyện) rằng artifact đã được đặt vào
`colab_artifacts/manifests/`. Claude sẽ kiểm tra theo checklist sau —
**không tự suy diễn nếu thiếu**:

* [ ] Đủ 20 file theo danh sách ở [[COLAB_RUN_GUIDE]] Mục 6 (6 file manifest
  chính thức ở thư mục gốc + 14 file ở `eda_artifacts/`).
* [ ] `artifact_checksums.json` chứa sha256 của các manifest/artifact
  chính, và các giá trị này khớp với file thật trên đĩa (Claude tính lại
  sha256 để so sánh, không tin tưởng mù quáng vào file JSON).
* [ ] `split_validation_report.json` có `"status": "PASS"` — nếu không,
  Claude dừng lại và báo lỗi cụ thể, không tiếp tục dùng manifest đó.
* [ ] `environment.json` không phải toàn bộ là dữ liệu sandbox của Claude
  (tức người dùng đã thực sự chạy trên Colab, không phải chạy nhầm trong
  môi trường khác) — kiểm tra `colab_runtime: true` và có ít nhất
  `tensorflow_version`/`gpu_name` không phải `null` (trừ khi người dùng cố
  ý không dùng GPU, lúc đó `gpu_name` có thể `null` và cần ghi chú rõ).
* [ ] `dataset_summary.json`/`class_mapping.json` phản ánh dataset thật
  (số lớp, tên lớp khớp với những gì Kaggle `kaustubhb999/tomatoleaf` công
  bố — Claude có thể đối chiếu nhưng không tự bịa nếu không khớp, sẽ hỏi
  lại người dùng).
* [ ] Nếu `duplicate_label_conflicts.csv` không trống: Claude sẽ trình bày
  các group bị xung đột nhãn cho người dùng xem xét trước khi xác nhận
  loại khỏi split chính thức — đây là quyết định cần con người duyệt, theo
  [[EXPERIMENT_RULES]] (không tự động sửa nhãn).

### Bước 4 — Xác nhận trước khi sang Giai đoạn 3B

Chỉ sau khi checklist ở Bước 3 đạt đầy đủ (hoặc các điểm chưa đạt đã được
người dùng xác nhận xử lý), Claude mới được coi Giai đoạn 3A/4 là hoàn tất
về mặt dữ liệu và tiếp tục triển khai Notebook 01–05 (Giai đoạn 3B) dùng
đúng `train_manifest.csv`/`val_manifest.csv`/`test_manifest.csv` này — số
liệu vẫn là `null`/chưa có cho đến khi huấn luyện thật chạy trên Colab.

## 3. Áp dụng cho artifact huấn luyện mô hình (Giai đoạn 3B/5, tham khảo trước)

Khi Notebook 01–03 được triển khai đầy đủ, quy trình tương tự Mục 2 sẽ áp
dụng cho từng thư mục `colab_artifacts/custom_cnn/`,
`colab_artifacts/mobilenetv2/`, `colab_artifacts/efficientnetb0/`, kiểm tra
theo đúng schema và quy tắc resume tại [[ARTIFACT_SCHEMA]] (ví dụ:
`run_status_seed_{seed}.json` phải ở trạng thái `completed` cho cả 3 seed
trước khi `seed_results.csv`/`summary_results.json` được dùng trong báo cáo
so sánh). Chi tiết đầy đủ sẽ được bổ sung vào file này khi Giai đoạn 3B bắt
đầu.
