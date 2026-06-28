# COLAB_RUN_GUIDE_v3_1.md — Hướng dẫn chạy `00_dataset_eda_v3_1.ipynb` trên Google Colab

> **TRẠNG THÁI: Khắc phục 2 lỗi triển khai (Lỗi E, Lỗi F) phát hiện qua kiểm
> tra độc lập trực tiếp trên file `00_dataset_eda_v3.ipynb` (KHÔNG chạy trên
> Colab).** File hướng dẫn này áp dụng cho **`notebooks/00_dataset_eda_v3_1.ipynb`**,
> KHÔNG áp dụng cho v1/v2/v3. Cả ba file `00_dataset_eda.ipynb` (v1),
> `00_dataset_eda_v2.ipynb`, `00_dataset_eda_v3.ipynb` vẫn được giữ nguyên
> không sửa, nhưng **không nên dùng để tạo manifest mới** — v3 có nguy cơ ghi
> đè artifact của v2 (Lỗi E) và `run_log.txt` của v3 không thực sự xác nhận
> hoàn tất toàn bộ pipeline (Lỗi F). Xem `00_governance/DECISION_LOG.md`, mục
> "Bugfix v3.1 (2026-06-23)".

## 0. Hai lỗi đã sửa trong v3.1 (so với v3)

Người dùng tự kiểm tra độc lập trực tiếp trên mã nguồn `00_dataset_eda_v3.ipynb`
(không chạy trên Colab) và phát hiện:

* **Lỗi E — ghi đè artifact của v2**: v3 ghi artifact vào đúng
  `colab_artifacts/manifests/` — CÙNG đường dẫn mà `00_dataset_eda_v2.ipynb`
  đã dùng để tạo `tomato_eda_artifacts.zip` (artifact thật, đã bị audit độc
  lập kết luận `INVALID_FOR_TRAINING`, đang được giữ làm bằng chứng read-only
  trong `00_governance/RESULT_REGISTRY.md`). Nếu người dùng chạy v3 trên cùng
  Google Drive đã dùng cho v2, artifact v3 mới có thể ghi đè lên bằng chứng
  audit v2. **Sửa**: mỗi lần "Run all" sinh một `RUN_ID` riêng (timestamp UTC,
  định dạng `v3_1_<YYYYMMDDTHHMMSSZ>`), ghi vào
  `colab_artifacts/eda_runs/<RUN_ID>/manifests/` — không bao giờ trùng đường
  dẫn cũ của v2 hoặc giữa các lần chạy v3.1 với nhau. Có assertion tường minh
  trong notebook xác nhận `MANIFEST_DIR` mới không trùng đường dẫn cũ.
* **Lỗi F — `run_log.txt` không thực sự kết thúc bằng `STATUS=COMPLETED`
  phản ánh đúng trạng thái thật**: ở v3, `run_log.txt` được ghi (kèm dòng
  `STATUS=COMPLETED`) TRƯỚC khi tính checksum và tạo ZIP — nghĩa là nếu bước
  checksum hoặc ZIP thất bại sau đó, `run_log.txt` vẫn nói "COMPLETED" một
  cách sai sự thật, và file này cũng không được cập nhật lại sau đó. **Sửa**:
  `run_log.txt` chỉ được hoàn thiện (ghi dòng `STATUS=COMPLETED` cuối cùng)
  ở Bước 18.1 — SAU khi checksum và ZIP nháp đã xong; sau đó `run_metadata.json`
  được cập nhật `status="completed"`, ZIP cuối được dựng lại (gồm bản
  `run_log.txt`/`run_metadata.json` đã hoàn thiện), rồi notebook **mở lại
  ZIP cuối bằng `zipfile` để xác minh tính hợp lệ** trước khi coi là xong.
  Cell cuối cùng (Bước 19) không còn là tuyên bố Markdown — đây là một **cell
  CODE** đọc lại `run_metadata.json`/`run_log.txt`/
  `source_group_split_validation.json` từ đĩa và chỉ in
  `"EDA V3.1 COMPLETED SUCCESSFULLY"` nếu tất cả điều kiện thật sự đúng, nếu
  không sẽ `raise RuntimeError`.

Toàn bộ logic source-lineage/near-duplicate/dataset-tree/exact-duplicate của
v3 (sửa Lỗi A/B/C/D, xem `COLAB_RUN_GUIDE_v3.md`) được giữ nguyên không đổi
trong v3.1 — v3.1 chỉ thay đổi cách ghi artifact ra đĩa (đường dẫn theo
`RUN_ID` + thứ tự ghi `run_log.txt`/checksum/ZIP an toàn hơn), không thay đổi
bất kỳ phép tính/thuật toán EDA nào.

## 1. Trước khi mở Colab

Giống v3 (xem Mục 1 của `COLAB_RUN_GUIDE_v3.md`):

1. Tài khoản Google (Colab + Google Drive nếu `USE_GOOGLE_DRIVE = True`).
2. Tài khoản Kaggle + API token (`kaggle.json`) để tải dataset
   `kaustubhb999/tomatoleaf`.
3. File **`notebooks/00_dataset_eda_v3_1.ipynb`** — tải lên Google Drive hoặc
   mở trực tiếp trong Colab qua "File → Upload notebook". **Không dùng**
   `00_dataset_eda.ipynb` (v1), `00_dataset_eda_v2.ipynb`, hay
   `00_dataset_eda_v3.ipynb` — xem Mục 0.

## 2. Bật GPU

Không bắt buộc — Notebook 00 chỉ xử lý dữ liệu (CPU), không huấn luyện mô hình.

## 3. Chỉnh cấu hình (chỉ một cell, không cần sửa nơi khác)

Cell cấu hình của v3.1 **giống v3, không đổi gì**:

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

Logic mount Drive an toàn (idempotent) giữ nguyên như v2/v3.

## 4. Chạy "Runtime → Run all"

Giống v3, notebook chạy được từ đầu đến cuối bằng **Runtime → Run all**, kể
cả khi chạy lại nhiều lần trong cùng runtime (mỗi lần "Run all" sinh `RUN_ID`
mới — không cần dọn dẹp gì giữa các lần chạy). Hai điểm bắt buộc thực hiện
thủ công:

1. **Xác thực Kaggle** (upload `kaggle.json` hoặc Colab Secrets).
2. **Mount Google Drive** (nếu `USE_GOOGLE_DRIVE = True` và Drive chưa mount).

**[MỚI v3.1]** Nếu cell tạo `RUN_ROOT`/`run_metadata.json` báo lỗi "đã tồn
tại và đã ở trạng thái 'completed'" — đây là cơ chế bảo vệ chống ghi đè một
lần chạy đã hoàn tất (cực hiếm xảy ra, chỉ khi hai lần "Run all" trùng giây
UTC), đợi vài giây rồi chạy lại để sinh `RUN_ID` mới, KHÔNG tự sửa code để bỏ
qua kiểm tra này.

Nếu Bước 9 hoặc Bước 12 báo "DỪNG" (giống v3) — đây là hành vi đúng theo
thiết kế, đọc lỗi và báo lại cho Claude trước khi chạy lại.

**[MỚI v3.1] Bước 19 (cell cuối, CODE, không phải Markdown)** sẽ tự kiểm tra
lại toàn bộ artifact trên đĩa và chỉ in `"EDA V3.1 COMPLETED SUCCESSFULLY"`
nếu mọi điều kiện đúng. Nếu cell này `raise RuntimeError`, **toàn bộ lần
chạy KHÔNG được coi là hoàn tất** — đọc thông báo lỗi cụ thể và báo lại cho
Claude, kể cả nếu các cell trước đó không báo lỗi gì.

## 5. Những gì notebook v3.1 làm khác v3 (tóm tắt)

1. **[SỬA Lỗi E]** Cell định nghĩa đường dẫn artifact (ngay sau Bước 3 — mount
   Drive) sinh `RUN_ID = f"v3_1_{<timestamp UTC>}"` và
   `RUN_ROOT = PROJECT_ROOT / "colab_artifacts" / "eda_runs" / RUN_ID`, thay
   cho `colab_artifacts/manifests` cố định của v2/v3. Có assertion tường minh
   xác nhận `MANIFEST_DIR` mới khác đường dẫn cũ.
2. **[MỚI]** Artifact `run_metadata.json` (ghi tại `RUN_ROOT`, **không** nằm
   trong `eda_artifacts/` và **không** nằm trong ZIP) — vòng đời
   `status: "running"` (ngay sau khi tạo thư mục) → `"completed"` (Bước 18.1,
   chỉ khi toàn bộ pipeline kể cả ZIP cuối thành công) hoặc `"failed"` (nếu
   ZIP cuối không hợp lệ khi mở lại kiểm tra).
3. **[SỬA Lỗi F]** Thứ tự ghi an toàn 7 bước (Bước 16 → 18.1): ghi
   `run_log.txt` bản nháp (Bước 16) → tính checksum, loại trừ `run_log.txt`/
   `run_metadata.json`/`artifact_checksums.json` (Bước 17) → tạo ZIP nháp
   (Bước 18) → hoàn thiện `run_log.txt` thật (dòng cuối `STATUS=COMPLETED`) →
   cập nhật `run_metadata.json` → dựng lại ZIP CUỐI (đã chứa bản hoàn thiện)
   → mở lại ZIP bằng `zipfile`, gọi `testzip()` và đối chiếu đủ thành phần
   (Bước 18.1). Sau bước này, không file nào trong ZIP bị sửa lại nữa.
4. **[MỚI]** `artifact_checksums.json` đổi cấu trúc:
   `{"schema_version": "v3_1", "excluded_files": {...lý do loại trừ...},
   "checksums": {...}}` — loại trừ đúng 3 file (`run_log.txt`,
   `run_metadata.json`, `artifact_checksums.json` tự tham chiếu), nhiều hơn 1
   file (`run_log.txt`) so với v2/v3, vì `run_metadata.json` cũng thay đổi
   nội dung SAU bước tính checksum (xem `00_governance/DECISION_LOG.md` mục
   "Bugfix v3.1" — quyết định mở rộng này do Claude tự đề xuất, nằm ngoài yêu
   cầu gốc của người dùng).
5. **[SỬA Lỗi F]** Cell cuối cùng (Bước 19) đổi từ Markdown tuyên bố hoàn tất
   (ở v3) thành **cell CODE** đọc lại `run_metadata.json`/`run_log.txt`/
   `source_group_split_validation.json` từ đĩa + mở lại ZIP cuối, chỉ in
   `"EDA V3.1 COMPLETED SUCCESSFULLY"` nếu tất cả đúng, nếu không `raise`.
6. Toàn bộ logic Sec 3-8 (dataset tree, source-lineage, exact-duplicate
   selection, split theo `source_group_id`, leakage validation, near-duplicate
   chẩn đoán, bảng so sánh nguồn độc lập) **giữ nguyên 100% so với v3** — chỉ
   đường dẫn ghi artifact và thứ tự hoàn thiện `run_log.txt`/`run_metadata.json`/
   ZIP thay đổi.

## 6. Danh sách artifact cần kiểm tra sau khi chạy xong

Artifact nằm tại `colab_artifacts/eda_runs/<RUN_ID>/` (RUN_ID hiện trong log
console và trong `run_metadata.json`), KHÔNG còn ở `colab_artifacts/manifests/`
cố định như v2/v3:

* `colab_artifacts/eda_runs/<RUN_ID>/run_metadata.json` — **[MỚI v3.1]**, nằm
  ngoài `manifests/`, không nằm trong ZIP. Trường `status` phải là
  `"completed"` và `completed_at_utc` phải có giá trị (không `null`).
* `colab_artifacts/eda_runs/tomato_eda_artifacts_<RUN_ID>.zip` — ZIP cuối (nằm
  ngay dưới `eda_runs/`, không nằm trong thư mục `<RUN_ID>/`), đã được notebook
  tự mở lại và xác minh `testzip()` không lỗi. Console in thêm `ZIP_SHA256=...`
  để kiểm tra tính toàn vẹn sau khi tải về.
* `colab_artifacts/eda_runs/<RUN_ID>/manifests/` (gốc) — **6 file**, không đổi
  nội dung so với v3:

  ```text
  train_manifest.csv
  val_manifest.csv
  test_manifest.csv
  class_mapping.json
  split_summary.json
  split_validation_report.json
  ```

* `colab_artifacts/eda_runs/<RUN_ID>/manifests/eda_artifacts/` — **25 file**,
  nội dung giống v3, riêng `artifact_checksums.json` đổi cấu trúc (Mục 5,
  điểm 4):

  ```text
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
  dataset_tree_summary.json
  dataset_partition_summary.csv
  source_lineage_report.csv
  source_group_summary.json
  source_group_parse_failures.csv
  source_group_cross_partition_report.csv
  exact_duplicate_selection_report.csv
  source_group_split_validation.json
  source_group_distribution_by_split.csv
  near_duplicate_candidates_v3.csv
  near_duplicate_contact_sheet_v3.png
  source_lineage_contact_sheet.png
  source_group_class_comparison_table.csv
  ```

Tổng cộng **32 file** trong ZIP (6 manifest gốc + 25 `eda_artifacts/` + 1
`run_metadata.json` ở gốc ZIP). Bản gốc `run_metadata.json` vẫn nằm tại
`colab_artifacts/eda_runs/<RUN_ID>/run_metadata.json` (ngoài `manifests/`);
một bản copy được đưa vào ZIP cuối ở Bước 18.1.

**Kiểm tra nhanh quan trọng nhất**:

1. Output console của cell cuối (Bước 19) phải in đúng dòng
   `EDA V3.1 COMPLETED SUCCESSFULLY`. Nếu cell này báo lỗi (`RuntimeError`),
   **toàn bộ lần chạy chưa hoàn tất** dù các cell trước có vẻ chạy xong.
2. `run_metadata.json` → `status` phải là `"completed"`.
3. `run_log.txt` → dòng cuối cùng phải là `... STATUS=COMPLETED`.
4. `source_group_split_validation.json` → `status` phải là `"PASS"` (xác nhận
   Lỗi A vẫn được sửa đúng, không bị ảnh hưởng bởi thay đổi v3.1).

Nếu thiếu file nào, hoặc cell Bước 19 báo lỗi, xem
`documentation/TROUBLESHOOTING.md` trước khi báo cho Claude kiểm tra.

## 7. Sau khi chạy xong

Tải toàn bộ thư mục `colab_artifacts/eda_runs/<RUN_ID>/` (hoặc file ZIP cuối)
về máy, rồi làm theo `documentation/RESULT_IMPORT_GUIDE.md` để cung cấp
artifact cho Claude kiểm tra trước khi sang Giai đoạn 3B (huấn luyện mô hình).

**Lưu ý quan trọng:** Notebook 00 (v3.1) **không huấn luyện mô hình nào** và
**không tạo kết quả accuracy/F1 nào**. Đây chỉ là bước khắc phục 2 lỗi triển
khai (Lỗi E, Lỗi F) phát hiện qua kiểm tra độc lập trên mã nguồn v3, không
phải bước phân tích dữ liệu mới.
