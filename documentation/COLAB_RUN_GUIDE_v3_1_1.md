# COLAB_RUN_GUIDE_v3_1_1.md — Hướng dẫn chạy `00_dataset_eda_v3_1_1.ipynb` trên Google Colab

> **TRẠNG THÁI: Vá final verification từ v3.1 (Lỗi G).** File hướng dẫn này
> áp dụng cho **`notebooks/00_dataset_eda_v3_1_1.ipynb`**. Không dùng
> v1/v2/v3/v3.1 để tạo manifest mới. `00_dataset_eda_v3_1.ipynb` và
> `COLAB_RUN_GUIDE_v3_1.md` được giữ nguyên làm tài liệu lịch sử.

## 0. Lỗi G đã sửa trong v3.1.1 (so với v3.1)

Kiểm tra độc lập trên v3.1 phát hiện ba sai lệch nhỏ giữa audit, notebook và
tài liệu — **không liên quan thuật toán EDA**:

* **Cell cuối thiếu kiểm tra `split_validation_report.json`**: Bước 19 giờ đọc
  trực tiếp từ đĩa và yêu cầu `status == "PASS"`.
* **Cell cuối thiếu kiểm tra thành viên ZIP bắt buộc**: Bước 19 định nghĩa lại
  tập `REQUIRED_ZIP_MEMBERS` cố định trong cell (không dùng biến RAM từ Bước
  18.1).
* **Failure path Bước 18.1 chưa nhất quán**: nếu ZIP cuối không hợp lệ, notebook
  cập nhật `run_log.txt` (dòng cuối `STATUS=FAILED`), `run_metadata.json`
  (`status=failed`, `failed_at_utc`, `error`) — không giữ log kết thúc
  `STATUS=COMPLETED` khi thất bại. ZIP lỗi **không bị xóa**.

Toàn bộ logic source-lineage, split, exact-duplicate, near-duplicate **giữ
nguyên** so với v3.1.

## 1. Trước khi mở Colab

1. Tài khoản Google (Colab + Google Drive nếu `USE_GOOGLE_DRIVE = True`).
2. Tài khoản Kaggle + API token (`kaggle.json`) cho dataset
   `kaustubhb999/tomatoleaf`.
3. File **`notebooks/00_dataset_eda_v3_1_1.ipynb`** — upload lên Colab hoặc
   Drive. **Không dùng** `00_dataset_eda.ipynb`, `00_dataset_eda_v2.ipynb`,
   `00_dataset_eda_v3.ipynb`, hay `00_dataset_eda_v3_1.ipynb`.

## 2. Bật GPU

Không bắt buộc — Notebook 00 chỉ xử lý dữ liệu (CPU).

## 3. Cấu hình

Giống v3/v3.1 — chỉnh một cell cấu hình (`USE_GOOGLE_DRIVE`, `DATASET_SLUG`,
`SPLIT_SEED`, tỉ lệ 70/15/15). Logic mount Drive idempotent giữ nguyên.

## 4. Chạy "Runtime → Run all"

Mỗi lần "Run all" sinh `RUN_ID` mới (định dạng `v3_1_1_<YYYYMMDDTHHMMSSZ>`).

Thủ công: xác thực Kaggle + mount Drive (nếu bật).

Nếu cell tạo `RUN_ROOT` báo lỗi run đã `completed` — đợi vài giây rồi chạy lại
để sinh `RUN_ID` mới.

**Bước 19 (cell CODE cuối)** chỉ in `EDA V3.1.1 COMPLETED SUCCESSFULLY` khi:

* `run_metadata.json` (ngoài ZIP) → `status == "completed"`
* `split_validation_report.json` → `status == "PASS"`
* `source_group_split_validation.json` → `status == "PASS"`
* `run_log.txt` kết thúc `STATUS=COMPLETED`
* ZIP tồn tại, `testzip()` PASS, đủ `REQUIRED_ZIP_MEMBERS`

Nếu cell này `raise RuntimeError`, **lần chạy chưa hoàn tất** — đọc lỗi và báo
lại trong Cursor hoặc cung cấp log/artifact để kiểm tra.

## 5. `run_metadata.json` — vị trí và hai bản

**Bản gốc** (luôn tồn tại sau khi bắt đầu run):

```text
colab_artifacts/eda_runs/<RUN_ID>/run_metadata.json
```

**Bản copy trong ZIP cuối** (được copy vào `MANIFEST_DIR` ở Bước 18.1 trước khi
nén):

```text
run_metadata.json   (ở gốc ZIP, cùng cấp với train_manifest.csv, ...)
```

### Khi run thành công

* Metadata **ngoài ZIP**: `status = "completed"`, `completed_at_utc` có giá trị.
* Metadata **trong ZIP**: cùng nội dung `completed` (copy sau khi finalize).
* `run_log.txt` trong `eda_artifacts/`: dòng cuối `STATUS=COMPLETED`.
* Console Bước 19: `EDA V3.1.1 COMPLETED SUCCESSFULLY`.
* Console Bước 18.1: `ZIP_SHA256=...`.

### Khi ZIP validation thất bại (Bước 18.1)

* Metadata **ngoài ZIP**: `status = "failed"`, `completed_at_utc = null`,
  `failed_at_utc` và `error` được ghi.
* `run_log.txt` trên đĩa: dòng cuối `STATUS=FAILED` (có thêm
  `ZIP_VALIDATION_FAILED=...` trước đó).
* ZIP lỗi **không bị xóa** — giữ làm bằng chứng; **không dùng** ZIP đó.
* Cell Bước 19 **không** chạy thành công (notebook dừng ở Bước 18.1).

Không cập nhật bản metadata trong ZIP lỗi — ZIP đó đã bị đánh dấu không hợp lệ.

## 6. Artifact sau khi chạy xong

```text
colab_artifacts/eda_runs/<RUN_ID>/
├── run_metadata.json          # bản gốc
└── manifests/
    ├── train_manifest.csv
    ├── val_manifest.csv
    ├── test_manifest.csv
    ├── class_mapping.json
    ├── split_summary.json
    ├── split_validation_report.json
    ├── run_metadata.json      # bản copy (trước khi nén ZIP)
    └── eda_artifacts/         # 25 file (inventory, plots, validation, ...)

colab_artifacts/eda_runs/tomato_eda_artifacts_<RUN_ID>.zip
```

ZIP cuối chứa ít nhất 14 thành viên bắt buộc (cell Bước 19 kiểm tra đầy đủ
hơn khi chạy thật).

## 7. Kiểm tra nhanh

1. Bước 19 in `EDA V3.1.1 COMPLETED SUCCESSFULLY`.
2. `run_metadata.json` (ngoài ZIP) → `"status": "completed"`.
3. `run_log.txt` → dòng cuối chứa `STATUS=COMPLETED`.
4. `split_validation_report.json` → `"status": "PASS"`.
5. `source_group_split_validation.json` → `"status": "PASS"`.
6. ZIP mở được; `ZIP_SHA256` khớp sau khi tải về.

Nếu thiếu file hoặc Bước 19 lỗi: xem `documentation/TROUBLESHOOTING.md`, rồi
báo lại trong Cursor hoặc cung cấp artifact/lỗi để kiểm tra.

## 8. Sau khi chạy xong

Tải `colab_artifacts/eda_runs/<RUN_ID>/` hoặc ZIP cuối về máy. Làm theo
`documentation/RESULT_IMPORT_GUIDE.md`. **Không** sang huấn luyện (Notebook
01–05) trước khi artifact được audit độc lập.

Notebook 00 **không huấn luyện** và **không tạo accuracy/F1**.
