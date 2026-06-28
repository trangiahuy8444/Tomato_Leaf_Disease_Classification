# COLAB_RUN_GUIDE.md — Hướng dẫn chạy `00_dataset_eda.ipynb` trên Google Colab

> **TRẠNG THÁI: Đã viết phần Notebook 00 (Giai đoạn 3A).** Phần chạy
> Notebook 01–05 (huấn luyện, so sánh, inference demo — Giai đoạn 3B) sẽ
> được bổ sung vào file này khi các notebook đó được triển khai đầy đủ.
> Hiện tại file này chỉ hướng dẫn chạy **Notebook 00**.

## 1. Trước khi mở Colab

Cần có:

1. Tài khoản Google (để dùng Google Colab và, nếu chọn `USE_GOOGLE_DRIVE =
   True`, để lưu artifact lâu dài trên Google Drive).
2. Tài khoản Kaggle + API token (`kaggle.json`) để tải dataset
   `kaustubhb999/tomatoleaf`. Lấy token tại trang Kaggle: Account →
   Settings → API → "Create New Token" (tải file `kaggle.json`).
3. File `notebooks/00_dataset_eda.ipynb` từ thư mục dự án — tải lên Google
   Drive hoặc mở trực tiếp trong Colab qua "File → Upload notebook".

## 2. Bật GPU (khuyến nghị, không bắt buộc cho Notebook 00)

Notebook 00 chủ yếu là xử lý dữ liệu (CPU), không huấn luyện mô hình, nên
**không bắt buộc GPU**. Tuy nhiên nếu muốn tiết kiệm thời gian decode/hash
ảnh, có thể bật GPU runtime: Runtime → Change runtime type → Hardware
accelerator → GPU (T4) → Save. Việc bật GPU không ảnh hưởng logic của
Notebook 00.

## 3. Chỉnh cấu hình (chỉ một cell, không cần sửa nơi khác)

Notebook 00 có **đúng một cell cấu hình** gần đầu notebook:

```python
from pathlib import Path

USE_GOOGLE_DRIVE = True
PROJECT_ROOT = Path(
    "/content/drive/MyDrive/Tomato_Leaf_Disease_Classification"
)
DATASET_SLUG = "kaustubhb999/tomatoleaf"
SPLIT_SEED = 42
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15
```

* Nếu muốn lưu trữ lâu dài giữa các phiên Colab (khuyến nghị): giữ
  `USE_GOOGLE_DRIVE = True`, có thể đổi đường dẫn `PROJECT_ROOT` nếu muốn
  đặt ở vị trí khác trong Drive — không cần sửa cell nào khác.
* Nếu không muốn dùng Drive (ví dụ máy không có chỗ trống Drive, hoặc chỉ
  muốn test nhanh): đặt `USE_GOOGLE_DRIVE = False`. Notebook sẽ tự chuyển
  sang thư mục tạm `/content/tomato_leaf_eda_tmp/` và cung cấp bước nén +
  tải ZIP về máy ở cuối — **dữ liệu trong `/content/` mất khi runtime Colab
  bị thu hồi**, nên phải tải ZIP về ngay sau khi notebook chạy xong nếu
  chọn chế độ này.

## 4. Chạy "Runtime → Run all"

Notebook 00 được thiết kế chạy được từ đầu đến cuối bằng **Runtime → Run
all**, không cần chạy tay từng cell, không cần can thiệp giữa chừng — trừ
hai điểm sau, **bắt buộc thực hiện thủ công khi notebook yêu cầu**:

1. **Xác thực Kaggle**: notebook sẽ yêu cầu tải lên `kaggle.json` (qua
   `google.colab.files.upload()`) hoặc đọc từ Colab Secrets nếu đã cấu hình
   sẵn biến `KAGGLE_USERNAME`/`KAGGLE_KEY`. Chuẩn bị file `kaggle.json` từ
   Mục 1 sẵn để tải lên khi được hỏi.
2. **Mount Google Drive** (chỉ khi `USE_GOOGLE_DRIVE = True`): notebook sẽ
   mở popup xác thực Google tài khoản. Xác nhận quyền truy cập khi được
   hỏi.

Sau hai bước thủ công này, toàn bộ phần còn lại (tải dataset, kiểm tra cấu
trúc lớp, xây inventory, phát hiện duplicate, chia split, kiểm tra leakage,
xuất artifact, nén ZIP) chạy tự động, không cần thao tác thêm.

## 5. Những gì notebook sẽ làm (tóm tắt — chi tiết xem trong chính notebook)

1. Kiểm tra phiên bản Python/TensorFlow/Keras và GPU hiện có.
2. Đặt seed toàn cục (`SPLIT_SEED`) để tái lập.
3. Mount Drive (nếu chọn) hoặc dùng thư mục tạm.
4. Tải dataset Kaggle (`kaustubhb999/tomatoleaf`) qua Kaggle API.
5. Tự dò tìm thư mục dataset thật (không giả định cấu trúc trước).
6. Kiểm tra cấu trúc lớp thật (số lớp, tên lớp — không hard-code).
7. Xây inventory đầy đủ tất cả ảnh (`dataset_inventory.csv`).
8. Phát hiện ảnh lỗi/không decode được (`corrupt_images.csv`).
9. Phát hiện exact duplicate theo SHA256
   (`duplicate_exact_report.csv`, `duplicate_label_conflicts.csv`).
10. Tìm near-duplicate candidate bằng perceptual hash + band-LSH
    (`near_duplicate_candidates.csv`, `near_duplicate_contact_sheet.png`).
11. Chia 70/15/15 theo nhóm (group-aware), tôn trọng exact-duplicate group.
12. Xuất manifest chính thức (`train_manifest.csv`, `val_manifest.csv`,
    `test_manifest.csv`, `class_mapping.json`).
13. Chạy toàn bộ assertion chống leakage — **notebook sẽ DỪNG với lỗi rõ
    ràng** nếu phát hiện vi phạm (không tự "sửa" rồi tiếp tục).
14. Xuất toàn bộ 20 artifact bắt buộc (xem Mục 6, gồm cả `artifact_checksums.json`).
15. Nén toàn bộ thư mục `colab_artifacts/manifests/` (cả hai thư mục con,
    xem Mục 6) thành một file ZIP và cung cấp nút tải về
    (`google.colab.files.download(...)`).

## 6. Danh sách artifact cần kiểm tra sau khi chạy xong

Theo `src/config.py` (đã cố định ở Giai đoạn 3A), artifact được chia thành
**hai thư mục con** dưới `colab_artifacts/manifests/`:

* `colab_artifacts/manifests/` (gốc) — **manifest chính thức**, là đầu vào
  trực tiếp cho Notebook 01–05 sau này:

  ```text
  train_manifest.csv
  val_manifest.csv
  test_manifest.csv
  class_mapping.json
  split_summary.json
  split_validation_report.json
  ```

* `colab_artifacts/manifests/eda_artifacts/` — **artifact chẩn đoán/phụ
  trợ** của bước EDA (không phải đầu vào trực tiếp cho huấn luyện, nhưng
  bắt buộc phải có để kiểm tra chất lượng dữ liệu):

  ```text
  dataset_inventory.csv
  dataset_summary.json
  duplicate_exact_report.csv
  duplicate_label_conflicts.csv
  near_duplicate_candidates.csv
  corrupt_images.csv
  dataset_class_distribution.png
  split_class_distribution.png
  image_size_distribution.png
  sample_images.png
  near_duplicate_contact_sheet.png
  environment.json
  run_log.txt
  artifact_checksums.json
  ```

  (`artifact_checksums.json` chứa sha256 của file ở cả hai thư mục con.)

Sau khi Notebook 00 chạy "Run all" thành công, kiểm tra đủ 6 file ở thư mục
gốc và 14 file ở `eda_artifacts/` (trên Drive nếu `USE_GOOGLE_DRIVE = True`,
hoặc trong ZIP đã tải về nếu `False`) — tổng 20 file kể cả
`artifact_checksums.json`.

Nếu thiếu file nào, hoặc `run_log.txt` ghi lỗi/cảnh báo nghiêm trọng, xem
`documentation/TROUBLESHOOTING.md` trước khi báo cho Claude kiểm tra.

## 7. Sau khi chạy xong

Tải toàn bộ thư mục/ZIP artifact về máy, rồi làm theo
`documentation/RESULT_IMPORT_GUIDE.md` để cung cấp artifact cho Claude kiểm
tra trước khi sang Giai đoạn 3B (huấn luyện mô hình).

**Lưu ý quan trọng:** Notebook 00 **không huấn luyện mô hình nào** và
**không tạo kết quả accuracy/F1 nào**. Đây chỉ là bước chuẩn bị dữ liệu.
