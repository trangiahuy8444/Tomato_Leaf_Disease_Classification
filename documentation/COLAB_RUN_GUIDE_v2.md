# COLAB_RUN_GUIDE_v2.md — Hướng dẫn chạy `00_dataset_eda_v2.ipynb` trên Google Colab

> **TRẠNG THÁI: Bugfix cho 2 lỗi runtime phát hiện khi chạy
> `00_dataset_eda.ipynb` (v1) trên Colab thật.** File hướng dẫn này áp dụng
> cho **`notebooks/00_dataset_eda_v2.ipynb`**, KHÔNG áp dụng cho v1.
> `notebooks/00_dataset_eda.ipynb` (v1) vẫn được giữ nguyên không sửa, nhưng
> **không nên dùng để chạy lại** vì còn 2 lỗi runtime mô tả ở Mục 0 dưới đây.

## 0. Hai lỗi đã sửa trong v2 (so với v1)

* **Lỗi 1 — `FileNotFoundError: eda_src/reproducibility.py`**: v1 không tạo
  thư mục `eda_src/` trước khi ghi file vào đó bằng `%%writefile`. v2 thêm
  một cell tạo thư mục (`Path.mkdir(parents=True, exist_ok=True)`) ngay
  trước ba cell `%%writefile`, và một cell xác minh ngay sau đó.
* **Lỗi 2 — `ValueError: Mountpoint must not already contain files`**: v1
  gọi `drive.mount("/content/drive")` vô điều kiện, không kiểm tra trạng
  thái hiện tại. v2 thêm logic mount an toàn, có thể chạy lại nhiều lần
  trong cùng runtime, không xóa dữ liệu, tự chọn mountpoint khác nếu
  `/content/drive` đã có file cục bộ không phải Drive.

## 1. Trước khi mở Colab

Cần có:

1. Tài khoản Google (để dùng Google Colab và, nếu chọn `USE_GOOGLE_DRIVE =
   True`, để lưu artifact lâu dài trên Google Drive).
2. Tài khoản Kaggle + API token (`kaggle.json`) để tải dataset
   `kaustubhb999/tomatoleaf`. Lấy token tại trang Kaggle: Account →
   Settings → API → "Create New Token" (tải file `kaggle.json`).
3. File **`notebooks/00_dataset_eda_v2.ipynb`** từ thư mục dự án — tải lên
   Google Drive hoặc mở trực tiếp trong Colab qua "File → Upload notebook".
   **Không dùng `00_dataset_eda.ipynb` (v1)** — file đó còn hai lỗi mô tả ở
   Mục 0.

## 2. Bật GPU (khuyến nghị, không bắt buộc cho Notebook 00)

Notebook 00 chủ yếu là xử lý dữ liệu (CPU), không huấn luyện mô hình, nên
**không bắt buộc GPU**. Nếu muốn, bật qua: Runtime → Change runtime type →
Hardware accelerator → GPU (T4) → Save. Việc bật GPU không ảnh hưởng logic
của Notebook 00 (CPU runtime là đủ).

## 3. Chỉnh cấu hình (chỉ một cell, không cần sửa nơi khác)

Notebook v2 có **đúng một cell cấu hình** gần đầu notebook. Khác với v1,
cell này **không còn gán cứng `PROJECT_ROOT` trỏ vào `/content/drive`**:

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
  `USE_GOOGLE_DRIVE = True`. `PROJECT_ROOT` thật sẽ được notebook tự xác
  định **sau khi** Drive mount thành công (xem Mục 4) — không cần và
  không nên tự gán `PROJECT_ROOT` trong cell này.
* Nếu không muốn dùng Drive: đặt `USE_GOOGLE_DRIVE = False`. Notebook sẽ
  dùng `LOCAL_PROJECT_ROOT` (`/content/Tomato_Leaf_Disease_Classification`)
  và cung cấp bước nén + tải ZIP về máy ở cuối — **dữ liệu trong
  `/content/` mất khi runtime Colab bị thu hồi**, nên phải tải ZIP về ngay
  sau khi notebook chạy xong nếu chọn chế độ này.

**Quan trọng: không tự tạo thư mục `/content/drive` bằng tay trước khi chạy
notebook.** Việc tạo thư mục đó trước (ví dụ qua một cell `!mkdir` thủ công
hoặc qua file browser của Colab) sẽ khiến notebook coi `/content/drive` là
"đã có file cục bộ, chưa mount" và tự chuyển sang mountpoint khác
(`/content/gdrive`) để tránh xóa nhầm dữ liệu — không sai, nhưng không cần
thiết. Cứ để notebook tự tạo mountpoint khi cần.

## 4. Chạy "Runtime → Run all"

Notebook v2 được thiết kế chạy được từ đầu đến cuối bằng **Runtime → Run
all**, kể cả khi chạy lại lần hai trong cùng runtime — trừ hai điểm sau,
**bắt buộc thực hiện thủ công khi notebook yêu cầu**:

1. **Xác thực Kaggle**: notebook sẽ yêu cầu tải lên `kaggle.json` (qua
   `google.colab.files.upload()`) hoặc đọc từ Colab Secrets nếu đã cấu hình
   sẵn biến `KAGGLE_USERNAME`/`KAGGLE_KEY`. Chuẩn bị file `kaggle.json` từ
   Mục 1 sẵn để tải lên khi được hỏi.
2. **Mount Google Drive** (chỉ khi `USE_GOOGLE_DRIVE = True` và Drive chưa
   được mount sẵn trong runtime hiện tại): notebook sẽ mở popup xác thực
   tài khoản Google. Xác nhận quyền truy cập khi được hỏi.

Notebook v2 tự xử lý các tình huống mount sau, không cần can thiệp thêm:

* Drive chưa mount, `/content/drive` chưa tồn tại hoặc trống → mount bình
  thường vào `/content/drive`.
* Drive đã được mount sẵn trong runtime hiện tại (ví dụ do bạn đã mount ở
  một cell khác trước đó) → notebook nhận ra, **không mount lại**, dùng
  luôn mountpoint đang có.
* `/content/drive` có file cục bộ nhưng chưa phải Drive mount thật (ví dụ
  do v1 hoặc thao tác khác để lại) → notebook **không xóa gì cả**, in cảnh
  báo, và tự mount vào mountpoint sạch khác (`/content/gdrive`, hoặc tiếp
  theo nếu vẫn dirty). `PROJECT_ROOT` sẽ trỏ vào mountpoint thật sự được
  chọn — xem ở output cell mount để biết chính xác đường dẫn.
* Chạy lại toàn bộ notebook lần hai trong cùng runtime (Run all lần 2) →
  không lỗi, không tạo mountpoint mới, không xóa artifact đã tạo ở lần
  chạy trước, `PROJECT_ROOT` resolve về đúng vị trí như lần chạy đầu.

Sau hai bước thủ công ở trên, toàn bộ phần còn lại (tạo `eda_src/`, nhúng
module nội bộ, tải dataset, kiểm tra cấu trúc lớp, xây inventory, phát hiện
duplicate, chia split, kiểm tra leakage, xuất artifact, nén ZIP) chạy tự
động, không cần thao tác thêm.

## 5. Những gì notebook sẽ làm (tóm tắt — chi tiết xem trong chính notebook)

1. Kiểm tra phiên bản Python/TensorFlow/Keras và GPU hiện có.
2. Mount Drive an toàn (hoặc dùng thư mục tạm) → xác định `PROJECT_ROOT`
   thật → tạo `PROJECT_ROOT` và các thư mục artifact (chỉ sau khi đã có
   `PROJECT_ROOT` thật, không tạo trước khi mount).
3. Tạo thư mục `eda_src/` và nhúng `reproducibility.py`, `data_utils.py`,
   `visualization_utils.py` từ `src/` (bản sao chính xác) → xác minh đủ ba
   file → import.
4. Đặt seed toàn cục (`SPLIT_SEED`) để tái lập, sau khi `eda_src` đã import
   được.
5. Tải dataset Kaggle (`kaustubhb999/tomatoleaf`) qua Kaggle API.
6. Tự dò tìm thư mục dataset thật (không giả định cấu trúc trước).
7. Kiểm tra cấu trúc lớp thật (số lớp, tên lớp — không hard-code).
8. Xây inventory đầy đủ tất cả ảnh (`dataset_inventory.csv`).
9. Phát hiện ảnh lỗi/không decode được (`corrupt_images.csv`).
10. Phát hiện exact duplicate theo SHA256
    (`duplicate_exact_report.csv`, `duplicate_label_conflicts.csv`).
11. Tìm near-duplicate candidate bằng perceptual hash + band-LSH
    (`near_duplicate_candidates.csv`, `near_duplicate_contact_sheet.png`).
12. Chia 70/15/15 theo nhóm (group-aware), tôn trọng exact-duplicate group.
13. Xuất manifest chính thức (`train_manifest.csv`, `val_manifest.csv`,
    `test_manifest.csv`, `class_mapping.json`).
14. Chạy toàn bộ assertion chống leakage — **notebook sẽ DỪNG với lỗi rõ
    ràng** nếu phát hiện vi phạm (không tự "sửa" rồi tiếp tục).
15. Xuất toàn bộ 20 artifact bắt buộc (xem Mục 6, gồm cả `artifact_checksums.json`).
16. Nén toàn bộ thư mục `colab_artifacts/manifests/` (cả hai thư mục con,
    xem Mục 6) thành một file ZIP và cung cấp nút tải về
    (`google.colab.files.download(...)`).

## 6. Danh sách artifact cần kiểm tra sau khi chạy xong

Giống v1, không đổi — theo `src/config.py`:

* `colab_artifacts/manifests/` (gốc) — manifest chính thức:

  ```text
  train_manifest.csv
  val_manifest.csv
  test_manifest.csv
  class_mapping.json
  split_summary.json
  split_validation_report.json
  ```

* `colab_artifacts/manifests/eda_artifacts/` — artifact chẩn đoán/phụ trợ:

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

Sau khi `00_dataset_eda_v2.ipynb` chạy "Run all" thành công, kiểm tra đủ 6
file ở thư mục gốc và 14 file ở `eda_artifacts/` (trên Drive nếu
`USE_GOOGLE_DRIVE = True` — kiểm tra đúng mountpoint mà notebook đã in ra ở
cell mount, có thể là `/content/drive` hoặc một mountpoint thay thế; hoặc
trong ZIP đã tải về nếu `False`).

Nếu thiếu file nào, hoặc `run_log.txt` ghi lỗi/cảnh báo nghiêm trọng, xem
`documentation/TROUBLESHOOTING.md` trước khi báo cho Claude kiểm tra.

## 7. Sau khi chạy xong

Tải toàn bộ thư mục/ZIP artifact về máy, rồi làm theo
`documentation/RESULT_IMPORT_GUIDE.md` để cung cấp artifact cho Claude kiểm
tra trước khi sang Giai đoạn 3B (huấn luyện mô hình).

**Lưu ý quan trọng:** Notebook 00 (v2) **không huấn luyện mô hình nào** và
**không tạo kết quả accuracy/F1 nào**. Đây chỉ là bước chuẩn bị dữ liệu,
chỉ khác v1 ở hai điểm sửa lỗi mô tả ở Mục 0.
