# ARTIFACT_SCHEMA.md — Schema artifact & quy tắc resume cho Notebook 01–03

> **Historical reference (pre-v1_3 flat-file layout).**  
> **Canonical schema for official experiments:** `ARTIFACT_SCHEMA_v1_3.md` (per-run directories, notebooks `*_v1_3.ipynb`).  
> This file is retained for traceability — do not delete.

Viết trước khi Notebook 01–03 (Giai đoạn 3B, huấn luyện Custom CNN /
MobileNetV2 / EfficientNetB0) được triển khai đầy đủ, để mọi notebook huấn
luyện sau này tuân theo cùng một cấu trúc artifact — tránh tình trạng mỗi
notebook tự đặt định dạng riêng rồi khó resume/so sánh.

**Quan trọng — không tạo cấu trúc thư mục mới:** cấu trúc `colab_artifacts/`
(`manifests/`, `custom_cnn/`, `mobilenetv2/`, `efficientnetb0/`,
`comparison/`, `inference/`) đã được cố định từ Giai đoạn 1, xem
`colab_artifacts/README.md`. File này **chỉ bổ sung quy tắc resume và
trạng thái run** bên trong cấu trúc phẳng đã có — không đổi tên thư mục,
không thêm tầng `runs/` lồng nhau.

Notebook 00 (Giai đoạn 3A) **không tạo run nào** theo schema này — Notebook
00 chỉ tạo manifest dữ liệu (`colab_artifacts/manifests/`). Schema dưới đây
áp dụng từ Giai đoạn 3B (Notebook 01–03).

## 1. Tên model chính thức (đúng theo `colab_artifacts/README.md`)

Ba giá trị `model_name` hợp lệ, khớp đúng tên thư mục đã có sẵn:

```
custom_cnn
mobilenetv2
efficientnetb0
```

Notebook 01 ghi vào `colab_artifacts/custom_cnn/`, Notebook 02 ghi vào
`colab_artifacts/mobilenetv2/`, Notebook 03 ghi vào
`colab_artifacts/efficientnetb0/`. Notebook 04 (so sánh) đọc cả ba thư mục
này theo đúng tên cố định — không hard-code biến thể tên khác (ví dụ không
dùng `efficientnet_b0` có gạch dưới).

## 2. Đơn vị "run" = một (model, seed)

Mỗi `model_name` có đúng 3 seed: `SEEDS = [42, 123, 2026]` (xem
`src/config.py`). Mỗi seed là một run độc lập, nhưng artifact được lưu
**phẳng trong cùng thư mục model** (không tạo thư mục con `seed_42/`),
phân biệt bằng hậu tố `_seed_{seed}` trong tên file — đúng quy ước đã ghi ở
`colab_artifacts/README.md`:

```
colab_artifacts/<model_name>/
├── config.json                                  # cấu hình dùng chung cho cả 3 seed
├── environment.json                              # environment.json của session Colab đã train model này
├── run_status_seed_42.json                       # MỚI — trạng thái run, bổ sung ở file này
├── run_status_seed_123.json
├── run_status_seed_2026.json
├── seed_results.csv                              # tổng hợp metric 3 seed (chỉ ghi sau khi cả 3 completed)
├── summary_results.json                          # mean/std Macro F1 và các metric chính, 3 seed
├── training_history_seed_42.csv
├── training_history_seed_123.csv
├── training_history_seed_2026.csv
├── classification_report_seed_{42,123,2026}.csv
├── confusion_matrix_seed_{42,123,2026}.csv
├── best_model_seed_{42,123,2026}.keras           # checkpoint theo validation, KHÔNG theo test
├── training_curves_seed_{42,123,2026}.png
├── confusion_matrix_seed_{42,123,2026}.png
├── test_metrics_seed_{42,123,2026}.json           # MỚI — chỉ ghi sau khi run đó completed (xem Mục 4)
├── run_log.txt                                    # log chạy, có thể append qua nhiều session
└── artifact_checksums.json                        # sha256 toàn bộ file trên, cập nhật mỗi lần ghi
```

`test_metrics_seed_{seed}.json` chỉ được phép tồn tại (ghi lần đầu) sau khi
`run_status_seed_{seed}.json` có `state == "completed"` đối với phần
train/validation của đúng seed đó — đúng theo [[MODEL_SELECTION_POLICY]]
Mục 2 (test set chỉ dùng một lần sau khi thiết kế đã cố định cho từng seed).

`seed_results.csv` và `summary_results.json` (tổng hợp cả 3 seed) chỉ được
ghi/cập nhật sau khi **cả 3** `run_status_seed_*.json` đều `completed` —
không tổng hợp khi còn seed chưa xong, tránh hiểu nhầm số liệu tạm là số
liệu cuối.

## 3. `run_status_seed_{seed}.json` — schema bắt buộc

```json
{
  "model_name": "efficientnetb0",
  "seed": 42,
  "state": "completed",
  "created_at": "2026-06-21T10:00:00+00:00",
  "updated_at": "2026-06-21T10:45:00+00:00",
  "current_epoch": 23,
  "total_epochs_planned": 30,
  "early_stopped": true,
  "best_checkpoint_epoch": 18,
  "test_evaluated": true,
  "test_evaluated_at": "2026-06-21T10:46:00+00:00",
  "colab_session_note": "Mô tả ngắn để phân biệt session Colab (vd: 'session A, GPU T4'), KHÔNG có session ID thật ổn định trên Colab miễn phí.",
  "notes": ""
}
```

### Các trạng thái (`state`) hợp lệ

* `not_started` — run cho seed này đã được dự kiến nhưng chưa có epoch nào
  chạy, chưa có file artifact nào của seed này được ghi.
* `running` — đang huấn luyện trong session Colab hiện tại.
* `completed` — đã huấn luyện xong, checkpoint tốt nhất theo validation đã
  được lưu và xác minh đọc được. `test_evaluated` có thể `true` hoặc `false`
  tuỳ đã đánh giá test hay chưa, nhưng **không** ảnh hưởng việc state có
  phải `completed` hay không (state phản ánh việc train/val đã xong).
* `failed` — quá trình huấn luyện dừng bất thường (lỗi, hết RAM/GPU, hoặc
  bị ngắt) và **không** đủ điều kiện coi là `completed` (xem Mục 4).

Không có trạng thái nào khác ngoài 4 trạng thái trên.

## 4. Quy tắc resume

1. **Không bao giờ chạy lại (re-run) một seed đang ở trạng thái
   `completed`**, trừ khi người dùng yêu cầu rõ ràng (ví dụ muốn thử lại
   với thay đổi kiến trúc đã ghi log quyết định). Notebook phải đọc
   `run_status_seed_{seed}.json` trước khi bắt đầu training loop của seed
   đó.

2. Nếu một run đang ở trạng thái `running` nhưng runtime Colab trước đó đã
   bị ngắt kết nối (phiên mới phát hiện `running` nhưng không có quá trình
   huấn luyện nào đang chạy thật), **không tự động chuyển sang `failed`
   hoặc tự động chạy lại ngay**. Thay vào đó, notebook phải:
   - Xác minh artifact: `best_model_seed_{seed}.keras` có nạp được không
     (`keras.models.load_model` thử thành công), số dòng
     `training_history_seed_{seed}.csv` có khớp `current_epoch` không,
     checksum trong `artifact_checksums.json` có khớp file thật không.
   - Nếu artifact xác minh được và đủ để coi là một kết quả hợp lệ (ví dụ
     đã có checkpoint tốt nhất + early stopping đã kích hoạt), chuyển sang
     `completed`.
   - Nếu artifact không xác minh được (checkpoint hỏng/thiếu, lịch sử
     huấn luyện không khớp), chuyển sang `failed` và ghi rõ lý do vào
     `notes`, rồi mới cho phép chạy lại từ đầu cho seed đó.

3. **Không bao giờ ghi đè (overwrite) các file thuộc một seed đã
   `completed`.** Nếu cần chạy lại một seed đã `completed` theo yêu cầu rõ
   ràng của người dùng, đổi tên toàn bộ file của seed đó (thêm hậu tố
   `_superseded_<timestamp>`) trước khi ghi kết quả mới — không xóa kết
   quả cũ.

4. Artifact phải được lưu **ngay sau khi mỗi seed hoàn tất** (không dồn đến
   cuối notebook mới lưu tất cả) — giảm rủi ro mất toàn bộ kết quả khi
   Colab runtime bị thu hồi giữa các seed.

5. Mỗi lần ghi/cập nhật `run_status_seed_{seed}.json`, cập nhật `updated_at`
   và tính lại `artifact_checksums.json` cho các file artifact hiện có
   trong thư mục model.

## 5. Liên kết với các file khác

* Tiêu chí chọn mô hình cuối cùng dựa trên kết quả các run này:
  [[MODEL_SELECTION_POLICY]].
* Cấu trúc thư mục/tên file gốc đã cố định: `colab_artifacts/README.md`
  (Giai đoạn 1) — file này chỉ bổ sung `run_status_seed_*.json` và quy tắc
  resume, không thay đổi cấu trúc đó.
* Quy tắc preprocessing dùng chung/riêng theo backbone khi tạo các run này:
  ghi tại [[DECISION_LOG]] (sẽ thêm khi Notebook 01–03 triển khai ở Giai
  đoạn 3B).
* Quy tắc không bịa số liệu: [[EXPERIMENT_RULES]] Mục 3.
