# COLAB_RUN_GUIDE_v3.md — Hướng dẫn chạy `00_dataset_eda_v3.ipynb` trên Google Colab

> **TRẠNG THÁI: Khắc phục audit FAIL trên manifest sinh ra từ
> `00_dataset_eda_v2.ipynb`.** File hướng dẫn này áp dụng cho
> **`notebooks/00_dataset_eda_v3.ipynb`**, KHÔNG áp dụng cho v1/v2.
> `notebooks/00_dataset_eda.ipynb` (v1) và `notebooks/00_dataset_eda_v2.ipynb`
> vẫn được giữ nguyên không sửa, nhưng **không được dùng để tạo manifest cho
> Giai đoạn 3B** — artifact thật sinh ra từ v2 đã bị audit độc lập kết luận
> `FAIL — KHÔNG ĐƯỢC DÙNG CÁC MANIFEST HIỆN TẠI ĐỂ HUẤN LUYỆN` (xem
> `00_governance/DECISION_LOG.md`, mục "Audit độc lập manifest v2 →
> INVALID_FOR_TRAINING", 2026-06-22).

## 0. Bốn lỗi đã sửa trong v3 (so với v2)

Audit độc lập trên `tomato_eda_artifacts.zip` (artifact thật từ v2, dataset
Kaggle `kaustubhb999/tomatoleaf`) xác nhận 4 lỗi sau, đều đã được sửa trong
`src/data_utils.py`/`src/visualization_utils.py` và phản ánh trong notebook
v3:

* **Lỗi A — source-lineage leakage**: các biến thể augmentation của CÙNG
  một ảnh nguồn (SHA256 khác nhau nhưng cùng "nguồn") rơi vào nhiều split
  train/val/test khác nhau, vì v2 chỉ gộp nhóm theo `exact_duplicate_group`
  (SHA256), không thấy được lineage theo tên file. **Sửa**: thêm
  `source_group_id` (phục hồi từ tên file qua `parse_source_basename`) và
  dùng nó — không phải `exact_duplicate_group` — làm đơn vị không thể tách
  khi chia split (`group_aware_stratified_split_v3`).
* **Lỗi B — near-duplicate connected component không đáng tin**: v2 dùng
  union-find bắc cầu trên toàn dataset, tạo ra một cụm 2.475 ảnh xuyên cả
  10/10 lớp và cả 3 split. **Sửa**: near-duplicate ở v3
  (`near_duplicate_candidates_v3`) CHỈ mang tính chẩn đoán, so sánh trong
  CÙNG MỘT LỚP, KHÔNG union-find/gộp bắc cầu, dùng dHash, và KHÔNG được
  dùng để ràng buộc split.
* **Lỗi C — kiểm kê dataset thiếu**: `discover_dataset_root()` ở v2 dừng
  tại một partition con (`raw_dataset/tomato/train`) thay vì package root
  thật chứa mọi partition. **Sửa**: bổ sung `build_dataset_tree_summary`/
  `build_dataset_partition_summary` để duyệt và đối chiếu toàn bộ cây
  dataset trước khi suy ra layout.
* **Lỗi D — exact-duplicate vẫn tính trong evaluation**: 96 group exact
  duplicate (199 ảnh, 103 bản sao dư thừa) vẫn được tính khi v2 đánh giá.
  **Sửa**: `select_exact_duplicate_representatives()` chọn đúng 1 ảnh đại
  diện/nhóm SHA256 (không xoá dòng nào khỏi inventory, chỉ đánh dấu
  `selected_for_split=False`) trước khi chia/đánh giá.

## 1. Trước khi mở Colab

Cần có (giống v2):

1. Tài khoản Google (để dùng Google Colab và, nếu chọn `USE_GOOGLE_DRIVE =
   True`, để lưu artifact lâu dài trên Google Drive).
2. Tài khoản Kaggle + API token (`kaggle.json`) để tải dataset
   `kaustubhb999/tomatoleaf`. Lấy token tại trang Kaggle: Account →
   Settings → API → "Create New Token" (tải file `kaggle.json`).
3. File **`notebooks/00_dataset_eda_v3.ipynb`** từ thư mục dự án — tải lên
   Google Drive hoặc mở trực tiếp trong Colab qua "File → Upload notebook".
   **Không dùng `00_dataset_eda.ipynb` (v1) hay `00_dataset_eda_v2.ipynb`**
   — artifact từ hai file đó không hợp lệ để huấn luyện (xem Mục 0).

## 2. Bật GPU (khuyến nghị, không bắt buộc cho Notebook 00)

Notebook 00 chủ yếu là xử lý dữ liệu (CPU), không huấn luyện mô hình, nên
**không bắt buộc GPU**. Nếu muốn, bật qua: Runtime → Change runtime type →
Hardware accelerator → GPU (T4) → Save.

## 3. Chỉnh cấu hình (chỉ một cell, không cần sửa nơi khác)

Cell cấu hình của v3 giống v2 — không đổi gì:

```python
from pathlib import Path

USE_GOOGLE_DRIVE = True

PREFERRED_DRIVE_MOUNTPOINT = Path("/content/drive")
PROJECT_FOLDER_NAME = "Tomato_Leaf_Disease_Classification"

LOCAL_PROJECT_ROOT = (
    Path("/content") / PROJECT_FOLDER_NAME
)

DATASET_SLUG = "kaustubhb999/tomatoleaf"

SPLIT_SEED = 42
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15
```

* Nếu muốn lưu trữ lâu dài giữa các phiên Colab (khuyến nghị): giữ
  `USE_GOOGLE_DRIVE = True`.
* Nếu không muốn dùng Drive: đặt `USE_GOOGLE_DRIVE = False`. Notebook dùng
  `LOCAL_PROJECT_ROOT` và cung cấp bước nén + tải ZIP về máy ở cuối — dữ
  liệu trong `/content/` mất khi runtime Colab bị thu hồi.

Logic mount Drive an toàn (idempotent, không xoá file, tự chọn mountpoint
sạch nếu `/content/drive` đã có file cục bộ) giữ nguyên như v2 — xem Mục 4
của `COLAB_RUN_GUIDE_v2.md` nếu cần chi tiết lại.

## 4. Chạy "Runtime → Run all"

Notebook v3 chạy được từ đầu đến cuối bằng **Runtime → Run all**, kể cả khi
chạy lại lần hai trong cùng runtime — trừ hai điểm sau, **bắt buộc thực
hiện thủ công khi notebook yêu cầu**:

1. **Xác thực Kaggle**: tải lên `kaggle.json` (qua
   `google.colab.files.upload()`) hoặc đọc từ Colab Secrets nếu đã cấu hình
   sẵn `KAGGLE_USERNAME`/`KAGGLE_KEY`.
2. **Mount Google Drive** (chỉ khi `USE_GOOGLE_DRIVE = True` và Drive chưa
   được mount sẵn): xác nhận quyền truy cập khi popup hiện ra.

Sau hai bước thủ công ở trên, toàn bộ phần còn lại — tạo `eda_src/`, nhúng
module nội bộ, tải dataset, duyệt toàn bộ cây dataset (Sec 3), xây inventory
v3 (Sec 4-5), chia split theo `source_group_id` (Sec 6), kiểm tra leakage mở
rộng, chẩn đoán near-duplicate an toàn (Sec 7), bảng so sánh nguồn độc lập
theo lớp (Sec 8), xuất toàn bộ artifact, nén ZIP — chạy tự động, không cần
thao tác thêm. **Nếu Bước 9 (kiểm tra xung đột nhãn theo `source_group_id`)
hoặc Bước 12 (kiểm tra leakage mở rộng) báo "DỪNG"**, đây là hành vi đúng
theo thiết kế (không tự "sửa" rồi tiếp tục) — đọc thông báo lỗi, xem file
CSV liên quan, và báo lại cho Claude trước khi chạy lại.

## 5. Những gì notebook v3 làm khác v2 (tóm tắt — chi tiết xem trong chính notebook)

1. **[MỚI] Sec 3** — Duyệt toàn bộ cây dataset trước khi suy ra layout
   (`dataset_tree_summary.json`, `dataset_partition_summary.csv`) — sửa
   Lỗi C.
2. **Sec 4-5** — `build_inventory_v3()` tính luôn trong 1 lần gọi:
   `source_group_id`/`source_group_method` (sửa Lỗi A) và
   `is_exact_duplicate`/`selected_for_split`/`exclusion_reason` (sửa Lỗi D)
   — xuất `source_lineage_report.csv`, `source_group_summary.json`,
   `source_group_parse_failures.csv`, `source_group_cross_partition_report.csv`,
   `exact_duplicate_selection_report.csv`.
3. **Sec 6** — Chia 70/15/15 theo `source_group_id` (không phải
   `exact_duplicate_group`), chỉ tính ảnh `selected_for_split=True` — sửa
   Lỗi A + D đồng thời. Kiểm tra leakage mở rộng xác nhận không
   `source_group_id` nào xuất hiện ở nhiều hơn 1 split
   (`source_group_split_validation.json`, `source_group_distribution_by_split.csv`).
4. **Sec 7** — Near-duplicate giờ CHỈ chẩn đoán: so sánh trong cùng lớp,
   không union-find/gộp bắc cầu, không dùng để chia split — sửa Lỗi B
   (`near_duplicate_candidates_v3.csv`, `near_duplicate_contact_sheet_v3.png`,
   `source_lineage_contact_sheet.png`).
5. **[MỚI] Sec 8** — Bảng so sánh "số ảnh files vs. số nguồn độc lập" theo
   lớp, cảnh báo nếu một lớp có tỉ lệ nguồn độc lập/số ảnh thấp
   (`source_group_class_comparison_table.csv`).
6. Toàn bộ artifact v2 còn lại (inventory, corrupt images, dataset summary,
   4 biểu đồ PNG, environment, run log, checksums) được giữ nguyên logic,
   chỉ mở rộng số liệu để phản ánh các trường mới của v3.

## 6. Danh sách artifact cần kiểm tra sau khi chạy xong

* `colab_artifacts/manifests/` (gốc) — **6 file**, không đổi so với v2:

  ```text
  train_manifest.csv
  val_manifest.csv
  test_manifest.csv
  class_mapping.json
  split_summary.json
  split_validation_report.json
  ```

* `colab_artifacts/manifests/eda_artifacts/` — **25 file** (14 file giữ
  lại từ v2 + `artifact_checksums.json` tính lại + 13 file MỚI của v3, đổi
  tên `near_duplicate_candidates.csv`/`near_duplicate_contact_sheet.png`
  thành bản `_v3`):

  ```text
  # Giữ lại từ v2 (không đổi tên)
  dataset_inventory.csv
  dataset_summary.json
  duplicate_exact_report.csv
  duplicate_label_conflicts.csv
  corrupt_images.csv
  dataset_class_distribution.png
  split_class_distribution.png
  image_size_distribution.png
  sample_images.png
  environment.json
  run_log.txt
  artifact_checksums.json

  # MỚI ở v3 (Sec 3 — sửa Lỗi C)
  dataset_tree_summary.json
  dataset_partition_summary.csv

  # MỚI ở v3 (Sec 4 — sửa Lỗi A)
  source_lineage_report.csv
  source_group_summary.json
  source_group_parse_failures.csv
  source_group_cross_partition_report.csv

  # MỚI ở v3 (Sec 5 — sửa Lỗi D)
  exact_duplicate_selection_report.csv

  # MỚI ở v3 (Sec 6 — xác nhận sửa Lỗi A)
  source_group_split_validation.json
  source_group_distribution_by_split.csv

  # Đổi tên + sửa logic ở v3 (Sec 7 — sửa Lỗi B)
  near_duplicate_candidates_v3.csv
  near_duplicate_contact_sheet_v3.png
  source_lineage_contact_sheet.png

  # MỚI ở v3 (Sec 8)
  source_group_class_comparison_table.csv
  ```

Sau khi `00_dataset_eda_v3.ipynb` chạy "Run all" thành công, kiểm tra đủ 6
file ở thư mục gốc và 25 file ở `eda_artifacts/` (trên Drive nếu
`USE_GOOGLE_DRIVE = True`, hoặc trong `tomato_eda_artifacts_v3.zip` đã tải
về nếu `False`). `artifact_checksums.json` ghi sha256 của 30/31 file (không
tự ghi checksum của chính nó).

**Kiểm tra nhanh quan trọng nhất (xác nhận Lỗi A đã hết)**: mở
`source_group_split_validation.json`, trường `status` phải là `"PASS"`. Nếu
là bất kỳ giá trị khác, đây là dấu hiệu nghiêm trọng — KHÔNG dùng manifest,
báo lại cho Claude ngay.

Nếu thiếu file nào, hoặc `run_log.txt` ghi lỗi/cảnh báo nghiêm trọng, xem
`documentation/TROUBLESHOOTING.md` trước khi báo cho Claude kiểm tra.

## 7. Sau khi chạy xong

Tải toàn bộ thư mục/ZIP artifact về máy, rồi làm theo
`documentation/RESULT_IMPORT_GUIDE.md` để cung cấp artifact cho Claude kiểm
tra trước khi sang Giai đoạn 3B (huấn luyện mô hình).

**Lưu ý quan trọng:** Notebook 00 (v3) **không huấn luyện mô hình nào** và
**không tạo kết quả accuracy/F1 nào**. Đây chỉ là bước chuẩn bị dữ liệu,
khắc phục 4 lỗi mô tả ở Mục 0 mà audit độc lập phát hiện trên artifact thật
của v2.
